from decimal import Decimal
from django.conf import settings
from apps.catalog.models import Product


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product: Product, quantity: int = 1, override_quantity: bool = False):
        if not product.is_active or product.stock <= 0:
            return False, 'این محصول در حال حاضر ناموجود است.'

        product_id = str(product.id)
        current_qty = self.cart[product_id]['quantity'] if product_id in self.cart else 0
        new_qty = quantity if override_quantity else current_qty + quantity

        if new_qty <= 0:
            self.remove(product)
            return True, 'محصول از سبد خرید حذف شد.'

        if new_qty > product.stock:
            return False, f'حداکثر موجودی قابل سفارش برای «{product.name}» تعداد {product.stock} عدد است.'

        self.cart[product_id] = {
            'quantity': new_qty,
        }
        self.save()
        return True, 'سبد خرید بروزرسانی شد.'

    def remove(self, product: Product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        self.session[settings.CART_SESSION_ID] = {}
        self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = [int(pid) for pid in self.cart.keys()]
        products = Product.objects.filter(id__in=product_ids, is_active=True).select_related('category')
        products_by_id = {str(p.id): p for p in products}

        stale_ids = []
        for product_id, item in self.cart.items():
            product = products_by_id.get(product_id)
            if not product:
                stale_ids.append(product_id)
                continue

            qty = min(int(item.get('quantity', 1)), product.stock)
            if qty <= 0:
                stale_ids.append(product_id)
                continue

            unit_price = product.effective_price
            yield {
                'product': product,
                'quantity': qty,
                'unit_price': unit_price,
                'line_total': unit_price * qty,
                'exceeded_stock': int(item.get('quantity', 1)) > product.stock,
            }

        if stale_ids:
            for sid in stale_ids:
                self.cart.pop(sid, None)
            self.save()

    def __len__(self):
        return sum(int(item.get('quantity', 0)) for item in self.cart.values())

    def get_subtotal(self) -> Decimal:
        total = Decimal('0')
        for item in self:
            total += item['line_total']
        return total
