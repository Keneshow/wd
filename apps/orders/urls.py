from django.urls import path

from apps.orders.views import *
from .views import order_history

urlpatterns = [

    path('add-to-cart/', add_to_cart, name='add_to_cart'),
    path('remove-from-cart/', remove_from_cart, name='cart_remove'),
    path('change-qty/', change_qty, name='cart_change'),
    path('cart/', cart_view, name='cart'),
    path('checkout/', checkout_view, name='checkout'),
    path('orders/success/', success_view, name='success_view'),
    path('orders/history/', order_history, name='order_history'),
]
