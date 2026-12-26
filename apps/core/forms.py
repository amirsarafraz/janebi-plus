from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['full_name', 'email_or_phone', 'subject', 'message']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'نام و نام خانوادگی', 'class': 'form-control'}),
            'email_or_phone': forms.TextInput(attrs={'placeholder': 'ایمیل یا شماره تماس', 'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'placeholder': 'موضوع پیام', 'class': 'form-control'}),
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'متن پیام شما...', 'class': 'form-control'}),
        }
