from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ProfileForm, RegisterForm
from .models import CustomerProfile, Order, OrderItem, Restaurant


def restaurant_list(request):
    """Display all active restaurants."""
    restaurants = Restaurant.objects.filter(is_active=True).order_by('name')
    return render(
        request,
        'menuapp/restaurant_list.html',
        {'restaurants': restaurants},
    )


def menu_list(request, restaurant_id):
    """Display available menu items for a selected active restaurant."""
    restaurant = get_object_or_404(Restaurant, id=restaurant_id, is_active=True)
    menu_items = restaurant.menu_items.filter(available=True).order_by('name')
    return render(
        request,
        'menuapp/menu_list.html',
        {'restaurant': restaurant, 'menu_items': menu_items},
    )


def register(request):
    """Register a new customer account."""
    if request.user.is_authenticated:
        return redirect('restaurant_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
                    CustomerProfile.objects.get_or_create(user=user)
            except IntegrityError:
                form.add_error('username', 'A user with that username already exists.')
            else:
                messages.success(request, 'Account created successfully! Please log in.')
                return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'menuapp/register.html', {'form': form})


def login_view(request):
    """Authenticate and log in a user."""
    if request.user.is_authenticated:
        return redirect('restaurant_list')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            return redirect(next_url or 'restaurant_list')
    else:
        form = AuthenticationForm(request)

    return render(request, 'menuapp/login.html', {'form': form})


def logout_view(request):
    """Log out the current user and redirect to the login page."""
    auth_logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
@require_POST
def place_order(request, restaurant_id):
    """Validate selected quantities, create order atomically, email, and log."""
    restaurant = get_object_or_404(Restaurant, id=restaurant_id, is_active=True)
    available_items = restaurant.menu_items.filter(available=True).order_by('id')

    selected_items = []
    total_amount = Decimal('0.00')

    for item in available_items:
        raw_qty = request.POST.get(f'quantity_{item.id}', '0').strip()
        if raw_qty == '':
            raw_qty = '0'
        try:
            qty = int(raw_qty)
        except ValueError:
            messages.error(request, f'Invalid quantity entered for {item.name}.')
            return redirect('menu_list', restaurant_id=restaurant.id)

        if qty < 0:
            messages.error(request, f'Quantity for {item.name} cannot be negative.')
            return redirect('menu_list', restaurant_id=restaurant.id)

        if qty > 0:
            selected_items.append((item, qty))
            total_amount += item.price * qty

    if not selected_items:
        messages.error(request, 'Please select at least one item with quantity greater than 0.')
        return redirect('menu_list', restaurant_id=restaurant.id)

    with transaction.atomic():
        order = Order.objects.create(
            customer=request.user,
            restaurant=restaurant,
            total_amount=total_amount,
            status=Order.STATUS_PENDING,
        )
        order_items = [
            OrderItem.objects.create(
                order=order,
                menu_item=item,
                quantity=qty,
                price=item.price,
            )
            for item, qty in selected_items
        ]

    # 1) Send confirmation email safely
    recipient_email = request.user.email or 'customer@dinequick.local'
    item_lines = '\n'.join(
        f'- {oi.menu_item.name} x {oi.quantity} @ {oi.price}' for oi in order_items
    )
    try:
        send_mail(
            subject=f'DineQuick Order Confirmation #{order.id}',
            message=(
                f'Hi {request.user.first_name or request.user.username},\n\n'
                f'Thank you for ordering from {restaurant.name}!\n'
                f'Order ID: #{order.id}\n'
                f'Items:\n{item_lines}\n\n'
                f'Total Amount: {order.total_amount}\n'
                f'Status: {order.get_status_display()}\n'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient_email],
            fail_silently=False,
        )
    except Exception:
        messages.warning(request, 'Order placed, but confirmation email could not be sent.')

    # 2) Append log entry to orders_log.txt safely
    log_path = settings.BASE_DIR / 'orders_log.txt'
    log_file = None
    try:
        log_file = open(log_path, 'a', encoding='utf-8')
        timestamp = timezone.localtime(order.created_at).strftime('%Y-%m-%d %H:%M:%S')
        log_file.write(
            f'[{timestamp}] Order #{order.id} | Customer: {request.user.username} | '
            f'Restaurant: {restaurant.name} | Total: {order.total_amount} | Status: {order.status}\n'
        )
    except Exception:
        messages.warning(request, 'Order placed, but failed to write to orders_log.txt.')
    finally:
        if log_file is not None:
            log_file.close()

    return render(
        request,
        'menuapp/place_order.html',
        {
            'order': order,
            'order_items': order_items,
            'restaurant': restaurant,
        },
    )


@login_required
def profile(request):
    """View and update the authenticated user's CustomerProfile."""
    customer_profile, _ = CustomerProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=customer_profile)
        if form.is_valid():
            request.user.first_name = form.cleaned_data.get('name', '').strip()
            request.user.save()
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=customer_profile)

    recent_orders = (
        request.user.orders.select_related('restaurant')
        .prefetch_related('items__menu_item')
        .order_by('-created_at')[:10]
    )

    return render(
        request,
        'menuapp/profile.html',
        {
            'form': form,
            'profile': customer_profile,
            'recent_orders': recent_orders,
        },
    )
