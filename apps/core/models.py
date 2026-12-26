from django.db import models


class Banner(models.Model):
    title = models.CharField(max_length=150, verbose_name='عنوان بنر')
    subtitle = models.CharField(max_length=250, blank=True, verbose_name='توضیح کوتاه')
    image = models.ImageField(upload_to='banners/', verbose_name='تصویر بنر')
    link_url = models.CharField(max_length=255, default='/shop/', verbose_name='لینک مقصد')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    order = models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')

    class Meta:
        ordering = ['order', '-id']
        verbose_name = 'بنر تبلیغاتی'
        verbose_name_plural = 'بنرهای تبلیغاتی'

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    full_name = models.CharField(max_length=120, verbose_name='نام و نام خانوادگی')
    email_or_phone = models.CharField(max_length=150, verbose_name='ایمیل یا شماره تماس')
    subject = models.CharField(max_length=180, verbose_name='موضوع')
    message = models.TextField(verbose_name='پیام')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ارسال')
    is_read = models.BooleanField(default=False, verbose_name='بررسی شده')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'پیام تماس با ما'
        verbose_name_plural = 'پیام‌های تماس با ما'

    def __str__(self):
        return f'{self.full_name} - {self.subject}'
