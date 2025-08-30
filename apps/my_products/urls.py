from django.urls import path
from .views import home, store_or_catalog_view, product_detail

urlpatterns = [
    path('', home, name='home'),

    path('store/', store_or_catalog_view, {'template_name': 'store.html'}, name='store'),
    path('store/<slug:category_slug>/', store_or_catalog_view, {'template_name': 'store.html'}, name='store_by_category'),

    path('catalog/', store_or_catalog_view, {'template_name': 'catalogs.html'}, name='catalog'),
    path('catalog/<slug:category_slug>/', store_or_catalog_view, {'template_name': 'catalogs.html'}, name='catalog_by_category'),

    path('product/<int:pk>/', product_detail, name='product_detail'),

]
