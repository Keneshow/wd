
from .models import Category, Product
from django.shortcuts import render, get_object_or_404



def home(request):
    products = Product.objects.filter(is_active=True).prefetch_related('images')
    categories = Category.objects.all()
    return render(request, 'index.html', {
        'products': products,
        'categories': categories,
    })


def store_view(request, category_slug=None):
    return store_or_catalog_view(request, category_slug=category_slug, template_name='store.html')

def catalog_view(request, category_slug=None):
    return store_or_catalog_view(request, category_slug=category_slug, template_name='catalogs.html')


def store_or_catalog_view(request, category_slug=None, template_name='catalogs.html'):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True)

    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    return render(request, template_name, {
        'categories': categories,
        'products': products,
        'selected_category': selected_category,
    })



def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    return render(request, 'product.html', {'product': product})