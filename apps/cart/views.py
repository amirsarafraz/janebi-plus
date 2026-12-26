from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.catalog.models import Product
from .cart import Cart
from .forms import CartAddProductForm


def cart_detail(request):
    cart = Cart(request)
    items = list(cart)
    for entry in items:
        entry['update_form'] = CartAddProductForm(initial={
            'quantity': entry['quantity'],
            'override_quantity': True,
        })
        if entry['exceeded_stock']:
            messages.warning(
                request,
                f'تعداد «{entry["product"].name}» به دلیل محدودیت موجودی انبار به {entry["quantity"]} عدد تنظیم شد.'
            )
    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'cart_items': items,
        'subtotal': cart.get_subtotal(),
    })


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, is_active=True)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        override = form.cleaned_data['override_quantity']
        ok, msg = cart.add(product=product, quantity=quantity, override_quantity=override)
        if ok:
            messages.success(request, msg)
        else:
            messages.error(request, msg)
    else:
        messages.error(request, 'تعداد وارد شده معتبر نیست.')

    next_url = request.POST.get('next')
    if next_url and next_url.startswith('/'):
        return redirect(next_url)
    return redirect('cart:cart_detail')


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.info(request, f'«{product.name}» از سبد خرید حذف شد.')
    return redirect('cart:cart_detail')
