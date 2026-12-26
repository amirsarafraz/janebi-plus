from datetime import timedelta

from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.catalog.models import Category, Product
from apps.core.models import ContactMessage
from apps.orders.models import Order, OrderItem
from .forms import OrderStatusForm, ProductAdminForm

User = get_user_model()


def is_admin_user(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_admin_user, login_url='accounts:login')
def product_list(request):
    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    stock_filter = request.GET.get('stock', '').strip()

    products = Product.objects.select_related('category').order_by('-id')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if category_id.isdigit():
        products = products.filter(category_id=int(category_id))
    if stock_filter == 'in':
        products = products.filter(stock__gt=0)
    elif stock_filter == 'low':
        products = products.filter(stock__gt=0, stock__lte=5)
    elif stock_filter == 'out':
        products = products.filter(stock__lte=0)

    categories = Category.objects.all()
    return render(request, 'dashboard/products.html', {
        'products': products,
        'categories': categories,
        'q': q,
        'selected_category': category_id,
        'stock_filter': stock_filter,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def product_create(request):
    if request.method == 'POST':
        form = ProductAdminForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'محصول جدید با موفقیت ثبت شد.')
            return redirect('dashboard:products')
    else:
        form = ProductAdminForm()
    return render(request, 'dashboard/product_form.html', {
        'form': form,
        'page_title': 'افزودن محصول جدید',
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductAdminForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'تغییرات محصول ذخیره شد.')
            return redirect('dashboard:products')
    else:
        form = ProductAdminForm(instance=product)
    return render(request, 'dashboard/product_form.html', {
        'form': form,
        'product': product,
        'page_title': f'ویرایش محصول: {product.name}',
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def product_toggle_active(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        product.is_active = not product.is_active
        product.save(update_fields=['is_active'])
        messages.success(request, 'وضعیت نمایش محصول تغییر کرد.')
    return redirect('dashboard:products')


@user_passes_test(is_admin_user, login_url='accounts:login')
def product_delete(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        product.delete()
        messages.success(request, 'محصول حذف شد.')
    return redirect('dashboard:products')


@user_passes_test(is_admin_user, login_url='accounts:login')
def order_list(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    orders = Order.objects.select_related('user').order_by('-created_at')
    if q:
        q_clean = q.lstrip('#')
        query_filter = (
            Q(user__username__icontains=q)
            | Q(user__first_name__icontains=q)
            | Q(user__last_name__icontains=q)
        )
        if q_clean.isdigit():
            query_filter |= Q(id=int(q_clean))
        orders = orders.filter(query_filter)
    if status:
        orders = orders.filter(status=status)

    return render(request, 'dashboard/orders.html', {
        'orders': orders,
        'q': q,
        'selected_status': status,
        'status_choices': Order.STATUS_CHOICES if hasattr(Order, 'STATUS_CHOICES') else [],
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('user').prefetch_related('items__product'),
        pk=pk,
    )
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'وضعیت سفارش #{order.id} به‌روزرسانی شد.')
            return redirect('dashboard:order_detail', pk=order.pk)
    else:
        form = OrderStatusForm(instance=order)

    return render(request, 'dashboard/order_detail.html', {
        'order': order,
        'form': form,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def dashboard_home(request):
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    total_products = Product.objects.count()
    in_stock_products = Product.objects.filter(stock__gt=0, is_active=True).count()
    out_of_stock_products = Product.objects.filter(stock__lte=0).count()
    low_stock_products = Product.objects.filter(stock__gt=0, stock__lte=5).order_by('stock')[:6]

    total_users = User.objects.count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()

    valid_orders = Order.objects.exclude(status='cancelled')
    total_sales = valid_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    daily_sales = valid_orders.filter(created_at__gte=today_start).aggregate(total=Sum('total_amount'))['total'] or 0
    weekly_sales = valid_orders.filter(created_at__gte=week_ago).aggregate(total=Sum('total_amount'))['total'] or 0
    monthly_sales = valid_orders.filter(created_at__gte=month_ago).aggregate(total=Sum('total_amount'))['total'] or 0

    sales_by_day = (
        valid_orders.filter(created_at__gte=week_ago)
        .annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(total=Sum('total_amount'))
        .order_by('day')
    )
    sales_labels = [item['day'].strftime('%m/%d') for item in sales_by_day]
    sales_values = [float(item['total'] or 0) for item in sales_by_day]

    top_categories = (
        OrderItem.objects.exclude(order__status='cancelled')
        .values('product__category__name')
        .annotate(qty=Sum('quantity'))
        .order_by('-qty')[:5]
    )
    cat_labels = [c['product__category__name'] or 'سایر' for c in top_categories]
    cat_values = [int(c['qty'] or 0) for c in top_categories]

    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:7]

    context = {
        'total_products': total_products,
        'in_stock_products': in_stock_products,
        'out_of_stock_products': out_of_stock_products,
        'low_stock_products': low_stock_products,
        'total_users': total_users,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'total_sales': total_sales,
        'daily_sales': daily_sales,
        'weekly_sales': weekly_sales,
        'monthly_sales': monthly_sales,
        'recent_orders': recent_orders,
        'sales_labels': sales_labels,
        'sales_values': sales_values,
        'cat_labels': cat_labels,
        'cat_values': cat_values,
    }
    return render(request, 'dashboard/home.html', context)


class CategoryAdminForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'description', 'image', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


@user_passes_test(is_admin_user, login_url='accounts:login')
def category_list(request):
    q = request.GET.get('q', '').strip()
    categories = Category.objects.order_by('-id')
    if q:
        categories = categories.filter(name__icontains=q)

    return render(request, 'dashboard/categories.html', {
        'categories': categories,
        'q': q,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def category_create(request):
    if request.method == 'POST':
        form = CategoryAdminForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'دسته‌بندی جدید اضافه شد.')
            return redirect('dashboard:categories')
    else:
        form = CategoryAdminForm()

    return render(request, 'dashboard/category_form.html', {
        'form': form,
        'page_title': 'افزودن دسته‌بندی جدید',
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryAdminForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'دسته‌بندی ویرایش شد.')
            return redirect('dashboard:categories')
    else:
        form = CategoryAdminForm(instance=category)

    return render(request, 'dashboard/category_form.html', {
        'form': form,
        'page_title': f'ویرایش دسته‌بندی: {category.name}',
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def category_delete(request, pk):
    if request.method == 'POST':
        category = get_object_or_404(Category, pk=pk)
        category.delete()
        messages.success(request, 'دسته‌بندی حذف شد.')
    return redirect('dashboard:categories')


@user_passes_test(is_admin_user, login_url='accounts:login')
def user_list(request):
    q = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', '').strip()

    users = User.objects.order_by('-date_joined')
    if q:
        users = users.filter(
            Q(username__icontains=q)
            | Q(email__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
        )
    if role_filter == 'staff':
        users = users.filter(is_staff=True)
    elif role_filter == 'customer':
        users = users.filter(is_staff=False)

    return render(request, 'dashboard/users.html', {
        'users': users,
        'q': q,
        'role_filter': role_filter,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def user_toggle_active(request, pk):
    if request.method == 'POST':
        target_user = get_object_or_404(User, pk=pk)
        if target_user == request.user:
            messages.error(request, 'نمی‌توانید حساب خودتان را غیرفعال کنید.')
        else:
            target_user.is_active = not target_user.is_active
            target_user.save(update_fields=['is_active'])
            messages.success(request, 'وضعیت حساب کاربر تغییر کرد.')
    return redirect('dashboard:users')


@user_passes_test(is_admin_user, login_url='accounts:login')
def user_toggle_staff(request, pk):
    if request.method == 'POST':
        target_user = get_object_or_404(User, pk=pk)
        if target_user == request.user:
            messages.error(request, 'نمی‌توانید دسترسی ادمین حساب خودتان را تغییر دهید.')
        else:
            target_user.is_staff = not target_user.is_staff
            target_user.save(update_fields=['is_staff'])
            messages.success(request, 'دسترسی مدیریتی کاربر به‌روزرسانی شد.')
    return redirect('dashboard:users')


@user_passes_test(is_admin_user, login_url='accounts:login')
def inventory_list(request):
    q = request.GET.get('q', '').strip()
    filter_type = request.GET.get('filter', '').strip()

    products = Product.objects.select_related('category').order_by('stock', 'name')
    if q:
        products = products.filter(name__icontains=q)
    if filter_type == 'out':
        products = products.filter(stock__lte=0)
    elif filter_type == 'low':
        products = products.filter(stock__gt=0, stock__lte=5)
    elif filter_type == 'ok':
        products = products.filter(stock__gt=5)

    return render(request, 'dashboard/inventory.html', {
        'products': products,
        'q': q,
        'filter_type': filter_type,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def inventory_update(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        try:
            new_stock = int(request.POST.get('stock', product.stock))
            if new_stock < 0:
                messages.error(request, 'موجودی نمی‌تواند منفی باشد.')
            else:
                product.stock = new_stock
                product.save(update_fields=['stock'])
                messages.success(request, f'موجودی «{product.name}» به {new_stock} عدد تغییر یافت.')
        except (ValueError, TypeError):
            messages.error(request, 'مقدار موجودی معتبر نیست.')
    return redirect('dashboard:inventory')


@user_passes_test(is_admin_user, login_url='accounts:login')
def reports_view(request):
    now = timezone.now()
    period = request.GET.get('period', '30')

    valid_orders = Order.objects.exclude(status='cancelled')
    if period == 'today':
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        valid_orders = valid_orders.filter(created_at__gte=start_date)
    elif period == '7':
        valid_orders = valid_orders.filter(created_at__gte=now - timedelta(days=7))
    elif period == '30':
        valid_orders = valid_orders.filter(created_at__gte=now - timedelta(days=30))

    total_revenue = valid_orders.aggregate(total=Sum('total_amount'))['total'] or 0
    orders_count = valid_orders.count()
    avg_order_value = (total_revenue / orders_count) if orders_count > 0 else 0

    order_items = OrderItem.objects.filter(order__in=valid_orders)

    top_products = (
        order_items.values('product__name')
        .annotate(total_qty=Sum('quantity'), total_sales=Sum('unit_price'))
        .order_by('-total_qty')[:10]
    )

    top_categories = (
        order_items.values('product__category__name')
        .annotate(total_qty=Sum('quantity'))
        .order_by('-total_qty')[:6]
    )

    status_summary = (
        Order.objects.values('status')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    return render(request, 'dashboard/reports.html', {
        'period': period,
        'total_revenue': total_revenue,
        'orders_count': orders_count,
        'avg_order_value': avg_order_value,
        'top_products': top_products,
        'top_categories': top_categories,
        'status_summary': status_summary,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def contact_message_list(request):
    q = request.GET.get('q', '').strip()
    read_filter = request.GET.get('read', '').strip()

    contact_messages = ContactMessage.objects.all()
    if q:
        contact_messages = contact_messages.filter(
            Q(full_name__icontains=q)
            | Q(email_or_phone__icontains=q)
            | Q(subject__icontains=q)
            | Q(message__icontains=q)
        )
    if read_filter == 'unread':
        contact_messages = contact_messages.filter(is_read=False)
    elif read_filter == 'read':
        contact_messages = contact_messages.filter(is_read=True)

    return render(request, 'dashboard/contact_messages.html', {
        'contact_messages': contact_messages,
        'q': q,
        'read_filter': read_filter,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def contact_message_detail(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if not msg.is_read:
        msg.is_read = True
        msg.save(update_fields=['is_read'])

    return render(request, 'dashboard/contact_message_detail.html', {
        'msg': msg,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def contact_message_toggle_read(request, pk):
    if request.method == 'POST':
        msg = get_object_or_404(ContactMessage, pk=pk)
        msg.is_read = not msg.is_read
        msg.save(update_fields=['is_read'])
        messages.success(request, 'وضعیت پیام به‌روزرسانی شد.')
    return redirect('dashboard:contact_messages')


@user_passes_test(is_admin_user, login_url='accounts:login')
def contact_message_delete(request, pk):
    if request.method == 'POST':
        msg = get_object_or_404(ContactMessage, pk=pk)
        msg.delete()
        messages.success(request, 'پیام حذف شد.')
    return redirect('dashboard:contact_messages')


@user_passes_test(is_admin_user, login_url='accounts:login')
def shipping_list(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    orders = Order.objects.select_related('user').exclude(status='cancelled').order_by('-created_at')
    if q:
        q_clean = q.lstrip('#')
        query_filter = (
            Q(user__username__icontains=q)
            | Q(user__first_name__icontains=q)
            | Q(user__last_name__icontains=q)
        )
        if q_clean.isdigit():
            query_filter |= Q(id=int(q_clean))
        orders = orders.filter(query_filter)

    if status_filter:
        orders = orders.filter(status=status_filter)

    status_choices = Order.STATUS_CHOICES if hasattr(Order, 'STATUS_CHOICES') else []

    return render(request, 'dashboard/shipping.html', {
        'orders': orders,
        'q': q,
        'status_filter': status_filter,
        'status_choices': status_choices,
    })


@user_passes_test(is_admin_user, login_url='accounts:login')
def shipping_update_status(request, pk):
    if request.method == 'POST':
        order = get_object_or_404(Order, pk=pk)
        new_status = request.POST.get('status', '').strip()
        if new_status:
            order.status = new_status
            order.save(update_fields=['status'])
            messages.success(request, f'وضعیت ارسال سفارش #{order.id} به‌روزرسانی شد.')
    return redirect('dashboard:shipping')