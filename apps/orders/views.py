from django.http import JsonResponse, HttpResponse, HttpResponseRedirect
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string
from django.urls import reverse

from .forms import CheckoutForm
from .models import Order, ProductInOrder, Status
from apps.my_products.models import Product


# ==========================
# 🔧 Вспомогательные функции
# ==========================

def get_order(request):
    """Возвращает заказ из сессии или None."""
    order_id = request.session.get('order_id')
    return Order.objects.filter(id=order_id).first()


def render_cart_partial(order, request):
    items = order.items.select_related('my_product') if order else []
    total_price = sum(item.total_price for item in items)
    return render_to_string('orders/cart_item.html', {
        'items': items,
        'total_price': total_price,
    }, request=request)


def ajax_or_redirect(request, order):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_cart_partial(order, request)
        return HttpResponse(html)
    else:
        return redirect(reverse('cart'))


# ========================
# 📦 Представления корзины
# ========================

def cart_view(request):
    order = get_order(request)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_to_string('orders/cart_item.html', {
            'order': order,
            'items': order.items.select_related('my_product') if order else [],
            'total_price': sum(item.total_price for item in order.items.all()) if order else 0,
        }, request=request)
        return HttpResponse(html)

    items = order.items.select_related('my_product') if order else []
    total_price = sum(item.total_price for item in items)

    return render(request, 'orders/cart_item.html', {
        'order': order,
        'items': items,
        'total_price': total_price,
    })


from django.http import JsonResponse
from django.template.loader import render_to_string
from .models import Product, ProductInOrder, Order, Status
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

@csrf_protect
@require_POST
def add_to_cart(request):
    pid = request.POST.get('product_id')
    qty = max(1, int(request.POST.get('quantity', 1) or 1))

    # Получаем продукт
    product = Product.objects.filter(id=pid, is_active=True).first()
    if not product:
        return JsonResponse({'error': 'Product not found'}, status=404)

    # Получаем статус "В корзине"
    status, _ = Status.objects.get_or_create(name='В корзине')

    # Получаем или создаем заказ
    order = get_order(request)

    if not order:
        order = Order.objects.create(
            status=status,
            user=request.user if request.user.is_authenticated else None
        )
        request.session['order_id'] = order.id
    elif request.user.is_authenticated and not order.user:
        order.user = request.user
        order.save()

    # Получаем или создаем строку товара в заказе
    line, created = ProductInOrder.objects.get_or_create(
        order=order,
        my_product=product,
        defaults={'count': qty}
    )
    if not created:
        line.count += qty
        line.save()

    # Вычисляем общую цену корзины
    total_price = sum(item.total_price for item in order.items.all())

    # Рендерим HTML для корзины
    html = render_to_string('orders/cart_items.html', {
        'items': order.items.all(),
        'total_price': total_price
    })

    return JsonResponse({'html': html, 'total_price': total_price})




@csrf_protect
@require_POST
def remove_from_cart(request):
    pid = request.POST.get('product_id')
    order = get_order(request)
    if not order:
        return JsonResponse({'error': 'No active order'}, status=400)

    ProductInOrder.objects.filter(order=order, my_product_id=pid).delete()
    return ajax_or_redirect(request, order)


@csrf_protect
@require_POST
def change_qty(request):
    pid = request.POST.get('product_id')
    try:
        delta = int(request.POST.get('delta', 0))
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Invalid delta'}, status=400)

    order = get_order(request)
    if not order:
        return JsonResponse({'error': 'No active order'}, status=400)

    line = order.items.filter(my_product_id=pid).first()
    if not line:
        return JsonResponse({'error': 'Item not found'}, status=404)

    line.count = max(1, line.count + delta)
    line.save()

    return ajax_or_redirect(request, order)


# ========================
# 💳 Оформление и история
# ========================

@login_required
def checkout_view(request):
    order = get_order(request)
    if not order or not order.items.exists():
        return redirect('cart_view')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order.cust_name = form.cleaned_data['name']
            order.cust_phone = form.cleaned_data['phone']
            order.cust_email = form.cleaned_data['email']
            order.cust_address = form.cleaned_data['address']
            order.comments = form.cleaned_data['comments']
            order.user = request.user
            order.status, _ = Status.objects.get_or_create(name="Новый")
            order.save()

            request.session.pop('order_id', None)
            request.session['last_order_id'] = order.id

            return redirect('success_view')
    else:
        form = CheckoutForm(initial={
            'name': order.cust_name,
            'phone': order.cust_phone,
            'email': order.cust_email,
            'address': order.cust_address,
            'comments': order.comments,
        })

    items = order.items.select_related('my_product')
    total_price = sum(item.total_price for item in items)

    return render(request, 'orders/checkout.html', {
        'form': form,
        'order': order,
        'items': items,
        'total_price': total_price,
    })


@login_required
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    ).exclude(status__name='Корзина').order_by('-created')

    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def success_view(request):
    order_id = request.session.pop('last_order_id', None)
    order = Order.objects.filter(id=order_id, user=request.user).first() if order_id else None
    items = order.items.select_related('my_product') if order else []

    return render(request, 'orders/success.html', {
        'order': order,
        'items': items,
    })
