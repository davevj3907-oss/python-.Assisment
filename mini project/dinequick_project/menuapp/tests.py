import io
import shutil
import tempfile
from decimal import Decimal
from unittest import mock

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import CustomerProfile, MenuItem, Order, OrderItem, Restaurant

User = get_user_model()


class DineQuickTests(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.restaurant = Restaurant.objects.create(
            name='Spice Hub',
            address='123 MG Road, Mumbai',
            is_active=True,
        )
        self.inactive_restaurant = Restaurant.objects.create(
            name='Closed Bistro',
            address='456 Old Street',
            is_active=False,
        )
        self.item1 = MenuItem.objects.create(
            restaurant=self.restaurant,
            name='Paneer Tikka',
            description='Grilled cottage cheese',
            price=Decimal('250.50'),
            available=True,
        )
        self.item2 = MenuItem.objects.create(
            restaurant=self.restaurant,
            name='Butter Naan',
            description='Soft leavened bread',
            price=Decimal('45.00'),
            available=True,
        )
        self.unavailable_item = MenuItem.objects.create(
            restaurant=self.restaurant,
            name='Sold Out Dessert',
            price=Decimal('100.00'),
            available=False,
        )

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_admin_registrations_have_search_and_filter(self):
        for model in (Restaurant, MenuItem, Order, OrderItem, CustomerProfile):
            self.assertIn(model, admin.site._registry)
            model_admin = admin.site._registry[model]
            self.assertTrue(len(model_admin.search_fields) >= 1)
            self.assertTrue(len(model_admin.list_filter) >= 1)

    def test_public_pages_accessible(self):
        res_list = self.client.get(reverse('restaurant_list'))
        self.assertEqual(res_list.status_code, 200)
        self.assertContains(res_list, 'Spice Hub')
        self.assertNotContains(res_list, 'Closed Bistro')

        menu_res = self.client.get(reverse('menu_list', args=[self.restaurant.id]))
        self.assertEqual(menu_res.status_code, 200)
        self.assertContains(menu_res, 'Paneer Tikka')
        self.assertNotContains(menu_res, 'Sold Out Dessert')

        self.assertEqual(self.client.get(reverse('register')).status_code, 200)
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)

    def test_register_password_mismatch_and_success(self):
        bad_resp = self.client.post(
            reverse('register'),
            {
                'username': 'ananya',
                'first_name': 'Ananya',
                'email': 'ananya@example.com',
                'password': 'secret123',
                'confirm_password': 'wrong123',
            },
        )
        self.assertEqual(bad_resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='ananya').exists())

        ok_resp = self.client.post(
            reverse('register'),
            {
                'username': 'ananya',
                'first_name': 'Ananya',
                'email': 'ananya@example.com',
                'password': 'secret123',
                'confirm_password': 'secret123',
            },
        )
        self.assertRedirects(ok_resp, reverse('login'))
        user = User.objects.get(username='ananya')
        self.assertTrue(user.check_password('secret123'))
        self.assertTrue(CustomerProfile.objects.filter(user=user).exists())

        dup_resp = self.client.post(
            reverse('register'),
            {
                'username': 'ananya',
                'first_name': 'Ananya',
                'email': 'ananya@example.com',
                'password': 'secret123',
                'confirm_password': 'secret123',
            },
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertContains(dup_resp, 'already exists')

        with mock.patch('menuapp.forms.RegisterForm.save', side_effect=IntegrityError('UNIQUE')):
            race_resp = self.client.post(
                reverse('register'),
                {
                    'username': 'freshuser',
                    'first_name': 'Fresh',
                    'email': 'fresh@example.com',
                    'password': 'secret123',
                    'confirm_password': 'secret123',
                },
            )
            self.assertEqual(race_resp.status_code, 200)
            self.assertContains(race_resp, 'already exists')

    def test_login_and_logout(self):
        User.objects.create_user(username='rahul', password='password123', email='rahul@example.com')
        login_resp = self.client.post(
            reverse('login'),
            {'username': 'rahul', 'password': 'password123'},
        )
        self.assertRedirects(login_resp, reverse('restaurant_list'))

        logout_resp = self.client.post(reverse('logout'))
        self.assertRedirects(logout_resp, reverse('login'))

    def test_place_order_requires_login_and_post(self):
        resp = self.client.post(reverse('place_order', args=[self.restaurant.id]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('login'), resp.url)

        User.objects.create_user(username='rahul', password='password123')
        self.client.login(username='rahul', password='password123')
        get_resp = self.client.get(reverse('place_order', args=[self.restaurant.id]))
        self.assertEqual(get_resp.status_code, 405)

    def test_place_order_validation_and_success(self):
        user = User.objects.create_user(
            username='rahul',
            password='password123',
            email='rahul@example.com',
            first_name='Rahul',
        )
        self.client.login(username='rahul', password='password123')

        # Negative quantity rejected
        neg_resp = self.client.post(
            reverse('place_order', args=[self.restaurant.id]),
            {f'quantity_{self.item1.id}': '-1', f'quantity_{self.item2.id}': '1'},
        )
        self.assertRedirects(neg_resp, reverse('menu_list', args=[self.restaurant.id]))
        self.assertEqual(Order.objects.count(), 0)

        # Zero items rejected
        zero_resp = self.client.post(
            reverse('place_order', args=[self.restaurant.id]),
            {f'quantity_{self.item1.id}': '0', f'quantity_{self.item2.id}': '0'},
        )
        self.assertRedirects(zero_resp, reverse('menu_list', args=[self.restaurant.id]))
        self.assertEqual(Order.objects.count(), 0)

        # Valid order creates Order, OrderItems, sends email, logs file
        with override_settings(
            BASE_DIR=self.temp_dir,
            EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        ):
            from pathlib import Path

            with override_settings(BASE_DIR=Path(self.temp_dir)):
                ok_resp = self.client.post(
                    reverse('place_order', args=[self.restaurant.id]),
                    {
                        f'quantity_{self.item1.id}': '2',
                        f'quantity_{self.item2.id}': '3',
                    },
                )
                self.assertEqual(ok_resp.status_code, 200)
                self.assertEqual(Order.objects.count(), 1)
                order = Order.objects.first()
                expected_total = Decimal('250.50') * 2 + Decimal('45.00') * 3
                self.assertEqual(order.total_amount, expected_total)
                self.assertEqual(order.customer, user)
                self.assertEqual(order.items.count(), 2)
                self.assertEqual(len(mail.outbox), 1)
                self.assertIn(f'#{order.id}', mail.outbox[0].subject)

                log_content = (Path(self.temp_dir) / 'orders_log.txt').read_text(encoding='utf-8')
                self.assertIn(f'Order #{order.id}', log_content)
                self.assertIn('rahul', log_content)

    def test_profile_update_with_photo(self):
        user = User.objects.create_user(
            username='meera',
            password='password123',
            email='meera@example.com',
            first_name='Meera',
        )
        self.client.login(username='meera', password='password123')

        image_io = io.BytesIO()
        Image.new('RGB', (50, 50), color='orange').save(image_io, format='PNG')
        image_io.seek(0)
        uploaded_photo = SimpleUploadedFile(
            'avatar.png',
            image_io.read(),
            content_type='image/png',
        )

        with override_settings(MEDIA_ROOT=self.temp_dir):
            resp = self.client.post(
                reverse('profile'),
                {
                    'name': 'Meera Sharma',
                    'phone': '9876543210',
                    'photo': uploaded_photo,
                },
            )
            self.assertRedirects(resp, reverse('profile'))

            user.refresh_from_db()
            self.assertEqual(user.first_name, 'Meera Sharma')
            profile_obj = CustomerProfile.objects.get(user=user)
            self.assertEqual(profile_obj.phone, '9876543210')
            self.assertTrue(bool(profile_obj.photo.name))
