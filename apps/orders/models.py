from decimal import Decimal
from django.conf import settings
from django.db import models
from apps.catalog.models import Product


class Order(models.Model):
    class DeliveryMethod(models.TextChoices):
        SHIPPING = 'shipping', 'ارسال به آدرس'
        PICKUP = 'pickup', 'تحویل حضوری'

    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار بررسی'
        CONFIRMED = 'confirmed', 'تأیید شده'
        PROCESSING = 'processing', 'در حال آماده‌سازی'
        SHIPPED = 'shipped', 'ارسال شده / آماده تحویل'
        DELIVERED = 'delivered', 'تحویل داده شده'
        CANCELLED = 'cancelled', 'لغو شده'

    class PaymentMethod(models.TextChoices):
        COD_OR_POS = 'on_delivery', 'پرداخت در محل / حضوری'
        ONLINE_GATEWAY = 'online', 'درگاه پرداخت آنلاین (قابل توسعه)'

    class PaymentStatus(models.TextChoices):
        UNPAID = 'unpaid', 'پرداخت نشده'
        PAID = 'paid', 'پرداخت شده'
        FAILED = 'failed', 'ناموفق'

    order_number = models.CharField(max_length=32, unique=True, verbose_name='شماره سفارش')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='کاربر'
    )
    full_name = models.CharField(max_length=150, verbose_name='نام و نام خانوادگی تحویل‌گیرنده')
    phone = models.CharField(max_length=20, verbose_name='شماره تماس')
    email = models.EmailField(blank=True, verbose_name='ایمیل')

    delivery_method = models.CharField(
        max_length=20,
        choices=DeliveryMethod.choices,
        default=DeliveryMethod.SHIPPING,
        verbose_name='روش تحویل'
    )
    city = models.CharField(max_length=100, blank=True, verbose_name='شهر')
    postal_code = models.CharField(max_length=20, blank=True, verbose_name='کد پستی')
    address = models.TextField(blank=True, verbose_name='آدرس کامل')
    notes = models.TextField(blank=True, verbose_name='یادداشت سفارش')

    subtotal_amount = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name='جمع کالاها')
    delivery_fee = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name='هزینه ارسال')
    total_amount = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name='مبلغ نهایی')

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='وضعیت سفارش'
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.COD_OR_POS,
        verbose_name='روش پرداخت'
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.UNPAID,
        verbose_name='وضعیت پرداخت'
    )
    gateway_authority = models.CharField(
        max_length=120,
        blank=True,
        verbose_name='شناسه موقت تراکنش درگاه'
    )
    gateway_reference = models.CharField(
        max_length=120,
        blank=True,
        verbose_name='کد پیگیری درگاه'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت سفارش')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'

    def recalculate_totals(self):
        subtotal = sum((item.line_total for item in self.items.all()), Decimal('0'))
        self.subtotal_amount = subtotal
        self.total_amount = subtotal + self.delivery_fee
        self.save(update_fields=['subtotal_amount', 'total_amount', 'updated_at'])

    def amount_for_gateway(self, multiplier: int = 1) -> int:
        return int(self.total_amount * Decimal(multiplier))

    def __str__(self):
        return f'سفارش {self.order_number} - {self.full_name}'


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        related_name='items',
        on_delete=models.CASCADE,
        verbose_name='سفارش'
    )
    product = models.ForeignKey(
        Product,
        related_name='order_items',
        on_delete=models.PROTECT,
        verbose_name='محصول'
    )
    product_name = models.CharField(max_length=200, verbose_name='نام محصول در زمان خرید')
    sku = models.CharField(max_length=60, verbose_name='کد محصول')
    unit_price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name='قیمت واحد (تومان)')
    quantity = models.PositiveIntegerField(verbose_name='تعداد')

    class Meta:
        verbose_name = 'قلم سفارش'
        verbose_name_plural = 'اقلام سفارش'

    @property
    def line_total(self) -> Decimal:
        return self.unit_price * self.quantity

    def __str__(self):
        return f'{self.product_name} × {self.quantity}'