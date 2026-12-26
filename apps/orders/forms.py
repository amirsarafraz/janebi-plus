from django import forms
from .models import Order


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'full_name',
            'phone',
            'email',
            'delivery_method',
            'city',
            'postal_code',
            'address',
            'payment_method',
            'notes',
        ]
        widgets = {
            'delivery_method': forms.RadioSelect,
            'payment_method': forms.RadioSelect,
            'address': forms.Textarea(attrs={'rows': 3, 'placeholder': 'خیابان، کوچه، پلاک، واحد'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'توضیحات تکمیلی (اختیاری)'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        delivery_method = cleaned_data.get('delivery_method')
        city = (cleaned_data.get('city') or '').strip()
        address = (cleaned_data.get('address') or '').strip()

        if delivery_method == Order.DeliveryMethod.SHIPPING:
            if not city:
                self.add_error('city', 'برای ارسال به آدرس، وارد کردن شهر الزامی است.')
            if not address:
                self.add_error('address', 'برای ارسال به آدرس، وارد کردن آدرس کامل الزامی است.')

        phone = (cleaned_data.get('phone') or '').strip()
        if len(phone) < 8:
            self.add_error('phone', 'شماره تماس معتبر وارد کنید.')

        return cleaned_data
