from django.conf import settings
from django.db import models
from apps.my_products.models import Product
from django.db.models.signals import post_save, post_delete


class Status(models.Model):
    name = models.CharField(max_length=24, blank=True, null=True, default=None)
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Статус: {self.name}"

    class Meta:
        verbose_name = "Статус заказа"
        verbose_name_plural = "Статусы заказов"


class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True, default=None)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cust_email = models.EmailField(blank=True, null=True, default=None)
    cust_name = models.CharField(max_length=64, blank=True, null=True, default=None)
    cust_phone = models.CharField(max_length=48, blank=True, null=True, default=None)
    cust_address = models.CharField(max_length=128, blank=True, null=True, default=None)
    comments = models.TextField(blank=True, null=True, default=None)
    status = models.ForeignKey(Status, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Заказ: {self.id} {self.status.name if self.status else 'Без статуса'}"

    def get_total_quantity(self):
        items = self.productinorder_set.filter(is_active=True)  # с маленькой буквы!
        return sum(item.count for item in items)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"


class ProductInOrder(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    my_product = models.ForeignKey(Product, blank=True, null=True, default=None, on_delete=models.SET_NULL)
    count = models.IntegerField(default=1)
    price_per_item = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.my_product.name if self.my_product else 'Без продукта'}"

    class Meta:
        verbose_name = "Товар в заказе"
        verbose_name_plural = "Товары в заказах"

    def save(self, *args, **kwargs):
        if self.my_product:
            self.price_per_item = self.my_product.price
            self.total_price = self.count * self.price_per_item
        else:
            self.price_per_item = 0
            self.total_price = 0
        super().save(*args, **kwargs)


# Signals
def update_order_total(instance):
    order_id = instance.order_id
    if not Order.objects.filter(id=order_id).exists():
        return
    order = Order.objects.get(id=order_id)
    all_products_in_order = ProductInOrder.objects.filter(order=order, is_active=True)
    order.total_price = sum(item.total_price for item in all_products_in_order)
    order.save(update_fields=["total_price"])


def product_in_order_post_save(sender, instance, **kwargs):
    update_order_total(instance)

def product_in_order_post_delete(sender, instance, **kwargs):
    update_order_total(instance)

post_save.connect(product_in_order_post_save, sender=ProductInOrder)
post_delete.connect(product_in_order_post_delete, sender=ProductInOrder)
