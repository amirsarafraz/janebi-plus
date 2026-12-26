from decimal import Decimal, InvalidOperation
from django.db.models import Q, Case, When, Value, DecimalField
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, render
from .models import Category, Product


def product_list(request, category_slug=None):
    categories = Category.objects.filter(is_active=True)
    selected_category = None

    products = Product.objects.filter(is_active=True).select_related('category').annotate(
        effective_price_val=Coalesce('discount_price', 'price', output_field=DecimalField()),
        has_stock_order=Case(
            When(stock__gt=0, then=Value(0)),
            default=Value(1),
            output_field=DecimalField(),
        )
    )

    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=selected_category)

    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(brand__icontains=query)
            | Q(sku__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
        )

    brand = request.GET.get('brand', '').strip()
    if brand:
        products = products.filter(brand__icontains=brand)

    min_price_raw = request.GET.get('min_price', '').strip()
    if min_price_raw:
        try:
            min_price = Decimal(min_price_raw)
            products = products.filter(effective_price_val__gte=min_price)
        except InvalidOperation:
            pass

    max_price_raw = request.GET.get('max_price', '').strip()
    if max_price_raw:
        try:
            max_price = Decimal(max_price_raw)
            products = products.filter(effective_price_val__lte=max_price)
        except InvalidOperation:
            pass

    only_available = request.GET.get('in_stock') == '1'
    if only_available:
        products = products.filter(stock__gt=0)

    sort_by = request.GET.get('sort', 'newest')
    sort_map = {
        'newest': ('has_stock_order', '-created_at'),
        'price_asc': ('has_stock_order', 'effective_price_val', 'name'),
        'price_desc': ('has_stock_order', '-effective_price_val', 'name'),
        'name': ('has_stock_order', 'name'),
    }
    products = products.order_by(*sort_map.get(sort_by, sort_map['newest']))

    brands = (
        Product.objects.filter(is_active=True)
        .exclude(brand='')
        .values_list('brand', flat=True)
        .distinct()
        .order_by('brand')
    )

    context = {
        'categories': categories,
        'selected_category': selected_category,
        'products': products,
        'brands': brands,
        'filters': {
            'q': query,
            'brand': brand,
            'min_price': min_price_raw,
            'max_price': max_price_raw,
            'in_stock': only_available,
            'sort': sort_by,
        },
    }
    return render(request, 'catalog/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category'),
        slug=slug,
        is_active=True
    )
    related_products = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(pk=product.pk)
        .order_by('-is_featured', '-created_at')[:4]
    )
    return render(request, 'catalog/product_detail.html', {
        'product': product,
        'related_products': related_products,
    })
