from django.db import models
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)  # Для URL, например: "smartphones"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('products_by_category', kwargs={'category_slug': self.slug})

class Product(models.Model):
    name = models.CharField(max_length=64, blank=True, null=True, default=None)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    description = models.TextField(blank=True, null=True, default=None)
    is_active = models.BooleanField(default=True)

    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        related_name='products',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Товар: {self.name}"

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    @property
    def first_image_url(self):
        """Всегда возвращает URL картинки или заглушку."""
        img = self.images.filter(is_active=True).first()
        if img:
            return img.image.url
        return '/static/img/no-image.png'


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, blank=True, null=True, related_name='images')
    image = models.ImageField(upload_to='products_image/')
    is_active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Фото для: {self.product.name}"

    class Meta:
        verbose_name = "Фотография"
        verbose_name_plural = "Фотографии"



