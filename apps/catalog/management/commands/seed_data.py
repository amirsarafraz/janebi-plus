from decimal import Decimal
from django.core.management.base import BaseCommand
from apps.catalog.models import Category, Product
from apps.core.models import Banner


class Command(BaseCommand):
    help = 'ایجاد اطلاعات نمونه برای فروشگاه لوازم جانبی موبایل'

    def handle(self, *args, **options):
        categories_data = [
            ('قاب و کاور', 'انواع قاب ضدضربه، سیلیکونی و مگ‌سیف'),
            ('گلس و محافظ صفحه', 'گلس حرارتی، مات و محافظ لنز دوربین'),
            ('شارژر و کابل', 'آداپتور شارژ سریع PD و کابل‌های مقاوم'),
            ('پاوربانک', 'پاوربانک‌های پرظرفیت و فست‌شارژ'),
            ('هندزفری و ایرباد', 'ایرباد بی‌سیم، هندزفری بلوتوثی و سیمی'),
        ]

        categories = {}
        for name, desc in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'is_active': True}
            )
            categories[name] = cat

        products_data = [
            {
                'category': categories['قاب و کاور'],
                'name': 'قاب سیلیکونی مگ‌سیف ضدضربه',
                'brand': 'آیفون / عمومی',
                'sku': 'CASE-MS-01',
                'short_description': 'بافت نرم، آستر داخلی محافظ و حلقه مگنتی قوی',
                'description': 'مناسب استفاده روزمره با لبه‌های برجسته برای محافظت از نمایشگر و دوربین.',
                'price': Decimal('480000'),
                'discount_price': Decimal('420000'),
                'stock': 25,
                'is_featured': True,
            },
            {
                'category': categories['گلس و محافظ صفحه'],
                'name': 'گلس شیشه‌ای تمام‌صفحه ضدخش',
                'brand': 'سامسونگ / شیائومی',
                'sku': 'GLS-FG-02',
                'short_description': 'مقاومت بالا در برابر خط‌وخش و حفظ شفافیت لمس',
                'description': 'دارای پوشش ضد اثر انگشت و نصب آسان بدون ایجاد حباب.',
                'price': Decimal('220000'),
                'discount_price': None,
                'stock': 40,
                'is_featured': True,
            },
            {
                'category': categories['شارژر و کابل'],
                'name': 'شارژر دیواری سریع ۳۰ وات Type-C',
                'brand': 'یوگرین / عمومی',
                'sku': 'CHG-30W-03',
                'short_description': 'پشتیبانی از شارژ سریع با محافظت در برابر نوسان',
                'description': 'مناسب شارژ سریع گوشی‌ها و تبلت‌های مجهز به پورت USB-C.',
                'price': Decimal('890000'),
                'discount_price': Decimal('790000'),
                'stock': 18,
                'is_featured': True,
            },
            {
                'category': categories['شارژر و کابل'],
                'name': 'کابل بافته‌شده USB-C به USB-C طول ۱.۵ متر',
                'brand': 'عمومی',
                'sku': 'CBL-CC-04',
                'short_description': 'روکش کنفی مقاوم در برابر کشش و پارگی',
                'description': 'مناسب انتقال داده پایدار و شارژ پرقدرت روزانه.',
                'price': Decimal('290000'),
                'discount_price': None,
                'stock': 32,
                'is_featured': False,
            },
            {
                'category': categories['پاوربانک'],
                'name': 'پاوربانک ۲۰۰۰۰ میلی‌آمپر فست‌شارژ',
                'brand': 'شیائومی / عمومی',
                'sku': 'PWR-20K-05',
                'short_description': 'ظرفیت بالا برای سفر و استفاده طولانی‌مدت',
                'description': 'مجهز به خروجی‌های چندگانه و نمایشگر میزان شارژ باقیمانده.',
                'price': Decimal('1650000'),
                'discount_price': Decimal('1490000'),
                'stock': 12,
                'is_featured': True,
            },
            {
                'category': categories['هندزفری و ایرباد'],
                'name': 'ایرباد بی‌سیم بلوتوثی با کیس شارژ',
                'brand': 'عمومی',
                'sku': 'AUD-TWS-06',
                'short_description': 'اتصال پایدار، صدای شفاف و وزن سبک',
                'description': 'مناسب مکالمه، موسیقی و استفاده روزمره همراه با کیس شارژ قابل حمل.',
                'price': Decimal('1150000'),
                'discount_price': None,
                'stock': 15,
                'is_featured': False,
            },
        ]

        for p in products_data:
            Product.objects.get_or_create(
                sku=p['sku'],
                defaults={
                    'category': p['category'],
                    'name': p['name'],
                    'brand': p['brand'],
                    'short_description': p['short_description'],
                    'description': p['description'],
                    'price': p['price'],
                    'discount_price': p['discount_price'],
                    'stock': p['stock'],
                    'is_featured': p['is_featured'],
                    'is_active': True,
                }
            )

        Banner.objects.get_or_create(
            title='تخفیف ویژه لوازم جانبی اصلی',
            defaults={
                'subtitle': 'قاب، گلس، شارژر و پاوربانک با امکان ارسال به آدرس یا تحویل حضوری',
                'link_url': '/shop/',
                'is_active': True,
                'order': 1,
            }
        )

        self.stdout.write(self.style.SUCCESS('اطلاعات نمونه با موفقیت ایجاد شد.'))
