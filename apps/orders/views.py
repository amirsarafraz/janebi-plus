from decimal import Decimal
import uuid
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from apps.cart.cart import Cart
from apps.catalog.models import Product
from .forms import OrderCreateForm
from .models import Order, OrderItem

SHIPPING_FEE = Decimal('45000')
FREE_SHIPPING_THRESHOLD = Decimal('1500000')


def calculate_delivery_fee(delivery_method: str, subtotal: Decimal) -> Decimal:
    if delivery_method == Order.DeliveryMethod.PICKUP:
        return Decimal('0')
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        return Decimal('0')
    return SHIPPING_FEE


def _generate_order_number() -> str:
    date_part = timezone.now().strftime('%y%m%d')
    rand_part = uuid.uuid4().hex[:6].upper()
    return f'ORD-{date_part}-{rand_part}'


def order_create(request):
    cart = Cart(request)
    cart_items = list(cart)

    if not cart_items:
        messages.warning(request, 'سبد خرید شما خالی است.')
        return redirect('catalog:product_list')

    initial_data = {}
    if request.user.is_authenticated:
        full_name = request.user.get_full_name().strip() or request.user.username
        initial_data = {
            'full_name': full_name,
            'email': request.user.email,
        }
        if hasattr(request.user, 'profile'):
            prof = request.user.profile
            initial_data.update({
                'phone': prof.phone,
                'city': prof.city,
                'postal_code': prof.postal_code,
                'address': prof.address,
            })

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    locked_products = {}
                    for entry in cart_items:
                        prod_id = entry['product'].id
                        locked_prod = (
                            Product.objects.select_for_update()
                            .filter(pk=prod_id, is_active=True)
                            .first()
                        )
                        if not locked_prod or locked_prod.stock < entry['quantity']:
                            prod_name = entry['product'].name
                            avail = locked_prod.stock if locked_prod else 0
                            raise ValueError(
                                f'موجودی «{prod_name}» کافی نیست (موجودی فعلی: {avail} عدد).'
                            )
                        locked_products[prod_id] = locked_prod

                    subtotal = Decimal('0')
                    for entry in cart_items:
                        locked_prod = locked_products[entry['product'].id]
                        unit_price = locked_prod.effective_price
                        subtotal += unit_price * entry['quantity']

                    delivery_method = form.cleaned_data['delivery_method']
                    delivery_fee = calculate_delivery_fee(delivery_method, subtotal)

                    order = form.save(commit=False)
                    order.order_number = _generate_order_number()
                    if request.user.is_authenticated:
                        order.user = request.user
                    order.subtotal_amount = subtotal
                    order.delivery_fee = delivery_fee
                    order.total_amount = subtotal + delivery_fee
                    order.status = Order.Status.PENDING
                    order.payment_status = Order.PaymentStatus.UNPAID
                    order.save()

                    for entry in cart_items:
                        locked_prod = locked_products[entry['product'].id]
                        qty = entry['quantity']
                        OrderItem.objects.create(
                            order=order,
                            product=locked_prod,
                            product_name=locked_prod.name,
                            sku=locked_prod.sku,
                            unit_price=locked_prod.effective_price,
                            quantity=qty,
                        )
                        locked_prod.stock -= qty
                        locked_prod.save(update_fields=['stock', 'updated_at'])

                cart.clear()
                messages.success(request, f'سفارش شما با کد {order.order_number} با موفقیت ثبت شد.')
                return redirect('orders:order_success', order_number=order.order_number)

            except ValueError as exc:
                messages.error(request, str(exc))
        else:
            messages.error(request, 'لطفاً اطلاعات ثبت سفارش را بررسی کنید.')
    else:
        form = OrderCreateForm(initial=initial_data)

    subtotal = cart.get_subtotal()
    shipping_preview = calculate_delivery_fee(Order.DeliveryMethod.SHIPPING, subtotal)

    return render(request, 'orders/order_create.html', {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping_preview': shipping_preview,
        'free_shipping_threshold': FREE_SHIPPING_THRESHOLD,
    })


def order_success(request, order_number):
    order = get_object_or_404(Order.objects.prefetch_related('items'), order_number=order_number)
    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        order_number=order_number,
        user=request.user
    )
    return render(request, 'orders/order_detail.html', {'order': order})
