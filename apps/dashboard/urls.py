from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('products/', views.product_list, name='products'),
    path('products/add/', views.product_create, name='product_add'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/toggle/', views.product_toggle_active, name='product_toggle'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('orders/', views.order_list, name='orders'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('categories/', views.category_list, name='categories'),
    path('categories/add/', views.category_create, name='category_add'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('users/', views.user_list, name='users'),
    path('users/<int:pk>/toggle-active/', views.user_toggle_active, name='user_toggle_active'),
    path('users/<int:pk>/toggle-staff/', views.user_toggle_staff, name='user_toggle_staff'),
    path('inventory/', views.inventory_list, name='inventory'),
    path('inventory/<int:pk>/update/', views.inventory_update, name='inventory_update'),
    path('reports/', views.reports_view, name='reports'),
    path('messages/', views.contact_message_list, name='contact_messages'),
    path('messages/<int:pk>/', views.contact_message_detail, name='contact_message_detail'),
    path('messages/<int:pk>/toggle-read/', views.contact_message_toggle_read, name='contact_message_toggle_read'),
    path('messages/<int:pk>/delete/', views.contact_message_delete, name='contact_message_delete'),
    path('shipping/', views.shipping_list, name='shipping'),
    path('shipping/<int:pk>/update/', views.shipping_update_status, name='shipping_update'),
]