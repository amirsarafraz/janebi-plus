from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active')
    list_editable = ('is_active',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'sku', 'category', 'brand',
        'price', 'discount_price', 'stock',
        'is_featured', 'is_active'
    )
    list_filter = ('category', 'is_featured', 'is_active', 'brand')
    list_editable = ('price', 'discount_price', 'stock', 'is_featured', 'is_active')
    search_fields = ('name', 'sku', 'brand', 'description')
    prepopulated_fields = {'slug': ('name',)}
