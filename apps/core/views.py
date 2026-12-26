from django.contrib import messages
from django.shortcuts import redirect, render

from apps.catalog.models import Category, Product
from .forms import ContactForm
from .models import Banner


def home(request):
    banners = Banner.objects.filter(is_active=True)
    categories = Category.objects.filter(is_active=True)[:8]

    # همه محصولات فعال که بج دارند (فیلد badge خالی نیست) در یک لیست
    badge_products = (
        Product.objects.filter(is_active=True)
        .exclude(badge='')
        .select_related('category')
        .order_by('-created_at')[:12]
    )

    return render(request, 'core/home.html', {
        'banners': banners,
        'categories': categories,
        'badge_products': badge_products,
    })


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'پیام شما با موفقیت ثبت شد. به‌زودی با شما تماس می‌گیریم.')
            return redirect('core:contact')
        messages.error(request, 'لطفاً خطاهای فرم را بررسی و اصلاح کنید.')
    else:
        form = ContactForm()
    return render(request, 'core/contact.html', {'form': form})