from decimal import Decimal
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام دسته‌بندی')
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, blank=True, verbose_name='شناسه یکتا')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='تصویر دسته')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        ordering = ['name']
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:product_list_by_category', args=[self.slug])

    def __str__(self):
        return self.name


class Product(models.Model):
    BADGE_NONE = ''
    BADGE_DISCOUNT = 'discount'
    BADGE_POPULAR = 'popular'
    BADGE_NEW = 'new'
    BADGE_SPECIAL = 'special'
    BADGE_LIMITED = 'limited'

    BADGE_CHOICES = [
        (BADGE_NONE, 'بدون بج'),
        (BADGE_DISCOUNT, 'تخفیف‌دار'),
        (BADGE_POPULAR, 'محبوب'),
        (BADGE_NEW, 'جدید'),
        (BADGE_SPECIAL, 'پیشنهاد ویژه'),
        (BADGE_LIMITED, 'موجودی محدود'),
    ]

    category = models.ForeignKey(
        Category,
        related_name='products',
        on_delete=models.PROTECT,
        verbose_name='دسته‌بندی'
    )
    name = models.CharField(max_length=200, verbose_name='نام محصول')
    slug = models.SlugField(max_length=220, unique=True, allow_unicode=True, blank=True, verbose_name='شناسه یکتا')
    brand = models.CharField(max_length=100, blank=True, verbose_name='برند / سازگاری')
    sku = models.CharField(max_length=60, unique=True, verbose_name='کد محصول (SKU)')
    short_description = models.CharField(max_length=300, blank=True, verbose_name='خلاصه ویژگی‌ها')
    description = models.TextField(blank=True, verbose_name='توضیحات کامل و مشخصات فنی')
    price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name='قیمت (تومان)')
    discount_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        blank=True,
        null=True,
        verbose_name='قیمت ویژه / تخفیف (تومان)'
    )
    stock = models.PositiveIntegerField(default=0, verbose_name='موجودی انبار')
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name='تصویر اصلی')
    badge = models.CharField(
        max_length=20,
        choices=BADGE_CHOICES,
        default=BADGE_NONE,
        blank=True,
        verbose_name='بج / برچسب نمایشی'
    )
    is_featured = models.BooleanField(default=False, verbose_name='محصول ویژه')
    is_active = models.BooleanField(default=True, verbose_name='نمایش در فروشگاه')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name, allow_unicode=True) or 'product'
            self.slug = f'{base_slug}-{self.sku.lower()}'
        super().save(*args, **kwargs)

    @property
    def effective_price(self) -> Decimal:
        if self.discount_price and self.discount_price > 0 and self.discount_price < self.price:
            return self.discount_price
        return self.price

    @property
    def in_stock(self) -> bool:
        return self.is_active and self.stock > 0

    @property
    def discount_percent(self) -> int:
        if self.discount_price and self.discount_price < self.price and self.price > 0:
            diff = ((self.price - self.discount_price) / self.price) * 100
            return int(round(diff))
        return 0

    def get_absolute_url(self):
        return reverse('catalog:product_detail', args=[self.slug])

    def __str__(self):
        return f'{self.name} ({self.sku})'