from django.contrib import admin

from .models import CustomerProfile, MenuItem, Order, OrderItem, Restaurant


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'address', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'address')


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'restaurant', 'price', 'available')
    list_filter = ('available', 'restaurant')
    search_fields = ('name', 'description', 'restaurant__name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'restaurant', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'restaurant', 'created_at')
    search_fields = ('customer__username', 'customer__email', 'restaurant__name')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'menu_item', 'quantity', 'price')
    list_filter = ('menu_item__restaurant', 'order__status')
    search_fields = ('menu_item__name', 'order__customer__username')


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'phone', 'photo')
    list_filter = ('user__is_active',)
    search_fields = ('user__username', 'user__first_name', 'user__email', 'phone')
