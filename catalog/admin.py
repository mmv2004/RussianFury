from django.contrib import admin
from .models import Category, Supplier, Product, Tariff

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'currency', 'is_active')
    list_filter = ('is_active', 'currency')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'supplier', 'rub_price', 'is_active')
    list_filter = ('is_active', 'category', 'supplier')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'description')

@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('supplier', 'name', 'base_cost', 'cost_per_kg', 'is_active')
    list_filter = ('supplier', 'is_active')
