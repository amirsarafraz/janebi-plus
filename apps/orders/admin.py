from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'sku', 'unit_price', 'quantity', 'line_total')

    def line_total(self, obj):
        return f'{obj.line_total:,} تومان'
    line_total.short_description = 'جمع قلم'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number', 'full_name', 'phone', 'delivery_method',
        'status', 'payment_method', 'payment_status', 'total_amount', 'created_at'
    )
    list_filter = ('status', 'delivery_method', 'payment_method', 'payment_status', 'created_at')
    list_editable = ('status', 'payment_status')
    search_fields = ('order_number', 'full_name', 'phone', 'email')
    inlines = [OrderItemInline]
    readonly_fields = ('order_number', 'subtotal_amount', 'delivery_fee', 'total_amount', 'created_at', 'updated_at')
