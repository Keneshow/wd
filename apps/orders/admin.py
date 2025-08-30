from django.contrib import admin
from .models import Status, Order, ProductInOrder


class ProductInOrderInline(admin.TabularInline):
    model = ProductInOrder
    extra = 1
    readonly_fields = ['price_per_item', 'total_price', 'created', 'updated']
    fields = ['my_product', 'count', 'price_per_item', 'total_price', 'is_active']
    show_change_link = True


@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'is_active', 'created', 'updated']
    readonly_fields = ['created', 'updated']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'cust_name', 'cust_email', 'total_price', 'status', 'created', 'updated']
    inlines = [ProductInOrderInline]
    search_fields = ['cust_email', 'cust_name']
    list_filter = ['status']
    readonly_fields = ['created', 'updated']


@admin.register(ProductInOrder)
class ProductInOrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'my_product', 'count', 'price_per_item', 'total_price', 'is_active', 'created', 'updated']
    readonly_fields = ['created', 'updated']
    search_fields = ['order__cust_email', 'my_product__name']
    list_filter = ['is_active', 'created']
