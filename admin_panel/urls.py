from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='admin_dashboard'),
    path('products/', views.products_list, name='admin_products'),
    path('products/create/', views.product_create, name='admin_product_create'),
    path('orders/', views.orders_list, name='admin_orders'),
    path('orders/<int:order_id>/status/', views.change_order_status, name='admin_change_status'),
    path('settings/', views.settings_view, name='admin_settings'),
]
