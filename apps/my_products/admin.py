from django.contrib import admin
from .models import Product, ProductImage


from .models import Category, Product

from django.utils.text import slugify

class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {"slug": ("name",)}  # автоматически генерировать slug из name

admin.site.register(Category, CategoryAdmin)



class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ('created', 'updated')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created', 'updated']
    list_filter = ['is_active', 'created']
    search_fields = ['name', 'description']
    readonly_fields = ['created', 'updated']
    inlines = [ProductImageInline]


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_active', 'created', 'updated']
    list_filter = ['is_active', 'created']
    search_fields = ['product__name']
    readonly_fields = ['created', 'updated']
