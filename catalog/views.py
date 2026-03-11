from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_http_methods
from .models import Product, Category, Supplier, Tariff
from core.models import ExchangeRate


def index_view(request):
    """Главная страница"""
    featured_products = Product.objects.filter(is_active=True)[:6]
    return render(request, 'index.html', {
        'featured_products': featured_products,
    })


def catalog_view(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'supplier')
    
    # Фильтры
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    min_price = request.GET.get('min_price')
    if min_price:
        try:
            products = products.filter(rub_price__gte=float(min_price))
        except ValueError:
            pass
    
    max_price = request.GET.get('max_price')
    if max_price:
        try:
            products = products.filter(rub_price__lte=float(max_price))
        except ValueError:
            pass
    
    supplier_id = request.GET.get('supplier')
    if supplier_id:
        products = products.filter(supplier_id=supplier_id)
    
    categories = Category.objects.all()
    suppliers = Supplier.objects.filter(is_active=True)
    
    return render(request, 'catalog/catalog.html', {
        'products': products,
        'categories': categories,
        'suppliers': suppliers,
    })


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    # Получить курс валют для отображения оригинальной цены
    exchange_rates = {er.currency: er for er in ExchangeRate.objects.all()}
    
    return render(request, 'catalog/product_detail.html', {
        'product': product,
        'exchange_rates': exchange_rates,
    })
