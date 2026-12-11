from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
from django.views.decorators.http import require_POST

from .models import Restaurant, MenuItem, Order, OrderItem, CustomerProfile
from .forms import RegisterForm, ProfileForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            CustomerProfile.objects.create(user=user)
            login(request, user)
            return redirect('restaurant_list')
    else:
        form = RegisterForm()

    return render(request, 'menuapp/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('restaurant_list')
    else:
        form = AuthenticationForm()

    return render(request, 'menuapp/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('login')


def restaurant_list(request):
    restaurants = Restaurant.objects.all()
    return render(request, 'menuapp/restaurant_list.html',
                  {'restaurants': restaurants})


def menu_list(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    items = MenuItem.objects.filter(
        restaurant=restaurant,
        available=True
    )

    return render(request, 'menuapp/menu_list.html',
                  {'restaurant': restaurant, 'items': items})


@login_required
@require_POST
def place_order(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    selected_items = []
    total = 0

    for item in MenuItem.objects.filter(
        restaurant=restaurant,
        available=True
    ):
        quantity = int(request.POST.get(f'quantity_{item.id}', 0))

        if quantity < 0:
            return redirect('menu_list', restaurant_id=restaurant.id)

        if quantity > 0:
            selected_items.append((item, quantity))
            total += item.price * quantity

    if not selected_items:
        return redirect('menu_list', restaurant_id=restaurant.id)

    with transaction.atomic():
        order = Order.objects.create(
            customer=request.user,
            restaurant=restaurant,
            total_amount=total
        )

        for item, quantity in selected_items:
            OrderItem.objects.create(
                order=order,
                menu_item=item,
                quantity=quantity,
                price=item.price
            )

    try:
        send_mail(
            'DineQuick Order Confirmation',
            f'Your order #{order.id} has been placed. Total: Rs. {total}',
            settings.DEFAULT_FROM_EMAIL,
            [request.user.email],
            fail_silently=False,
        )
    except Exception as e:
        print("Email error:", e)

    file = None

    try:
        file = open('orders_log.txt', 'a')
        file.write(
            f"Order ID: {order.id}, Customer: {request.user.username}, "
            f"Total: Rs. {total}\n"
        )
    except OSError as e:
        print("File error:", e)
    finally:
        if file is not None:
            file.close()

    return render(request, 'menuapp/place_order.html',
                  {'order': order})


@login_required
def profile(request):
    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            profile = form.save(commit=False)
            request.user.first_name = form.cleaned_data['name']
            request.user.save()
            profile.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
        form.fields['name'].initial = request.user.first_name

    return render(request, 'menuapp/profile.html',
                  {'form': form, 'profile': profile})