from django import forms
from apps.catalog.models import Product
from apps.orders.models import Order
from django import forms
from apps.catalog.models import Category, Product
from apps.orders.models import Order

class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'slug',
            'category',
            'description',
            'price',
            'discount_price',
            'stock',
            'image',
            'badge',
            'is_featured',
            'is_active',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean(self):
        cleaned_data = super().clean()
        price = cleaned_data.get('price')
        discount_price = cleaned_data.get('discount_price')
        if price is not None and discount_price is not None and discount_price >= price:
            self.add_error('discount_price', 'قیمت تخفیف‌خورده باید کمتر از قیمت اصلی باشد.')
        return cleaned_data


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']


class CategoryAdminForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = [
            'name',
            'slug',
            'description',
            'image',
            'is_active',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }