from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from catalog.models import Product, Category, Supplier, Tariff
from orders.models import Order, OrderItem
from accounts.models import AdminUser, VKUser
from core.models import Settings, ExchangeRate
from .models import AdminLog
from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count, Q


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        vk_id = request.session.get('vk_id')
        if not vk_id:
            return redirect('vk_login')
        try:
            vk_user = VKUser.objects.get(vk_id=vk_id)
            admin_user = AdminUser.objects.get(vk_user=vk_user, is_active=True)
        except (VKUser.DoesNotExist, AdminUser.DoesNotExist):
            return render(request, 'error.html', {'message': 'Доступ запрещён'})
        request.admin_user = admin_user
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def dashboard(request):
    admin_user = request.admin_user
    
    # Статистика
    stats = {
        'new_orders': Order.objects.filter(status='new').count(),
        'total_revenue': Order.objects.filter(status='completed').aggregate(Sum('total'))['total__sum'] or 0,
        'total_products': Product.objects.filter(is_active=True).count(),
        'total_users': VKUser.objects.count(),
    }
    
    recent_orders = Order.objects.all()[:10]
    
    return render(request, 'admin_panel/dashboard.html', {
        'admin_user': admin_user,
        'stats': stats,
        'recent_orders': recent_orders,
    })


@admin_required
def products_list(request):
    admin_user = request.admin_user
    if admin_user.role not in ['manager', 'admin']:
        return render(request, 'error.html', {'message': 'Доступ запрещён'})
    
    products = Product.objects.all()
    return render(request, 'admin_panel/products_list.html', {
        'products': products,
        'admin_user': admin_user,
    })


@admin_required
def product_create(request):
    admin_user = request.admin_user
    if admin_user.role not in ['manager', 'admin']:
        return render(request, 'error.html', {'message': 'Доступ запрещён'})
    
    if request.method == 'POST':
        product = Product.objects.create(
            category_id=request.POST.get('category_id'),
            name=request.POST.get('name'),
            slug=request.POST.get('slug'),
            description=request.POST.get('description'),
            supplier_id=request.POST.get('supplier_id'),
            supplier_price=request.POST.get('supplier_price'),
            supplier_currency=request.POST.get('supplier_currency'),
            rub_price=request.POST.get('rub_price'),
            weight_kg=request.POST.get('weight_kg', 0.5),
        )
        
        AdminLog.objects.create(
            admin_user=admin_user,
            action='product_create',
            object_type='Product',
            object_id=product.id,
            object_str=product.name,
        )
        
        return redirect('admin_products')
    
    categories = Category.objects.all()
    suppliers = Supplier.objects.filter(is_active=True)
    return render(request, 'admin_panel/product_form.html', {
        'categories': categories,
        'suppliers': suppliers,
        'admin_user': admin_user,
    })


@admin_required
def orders_list(request):
    admin_user = request.admin_user
    
    orders = Order.objects.all()
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    return render(request, 'admin_panel/orders_list.html', {
        'orders': orders,
        'admin_user': admin_user,
    })


@admin_required
@require_http_methods(["POST"])
def change_order_status(request, order_id):
    admin_user = request.admin_user
    if admin_user.role not in ['logist', 'admin']:
        return JsonResponse({'success': False, 'error': 'Доступ запрещён'}, status=403)
    
    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get('status')
    
    if new_status not in dict(Order.STATUS_CHOICES):
        return JsonResponse({'success': False, 'error': 'Неверный статус'}, status=400)
    
    old_status = order.status
    order.status = new_status
    order.save()
    
    # Логирование
    from accounts.models import OrderStatusHistory
    OrderStatusHistory.objects.create(
        order=order,
        admin_user=admin_user,
        old_status=old_status,
        new_status=new_status,
        comment=request.POST.get('comment', ''),
    )
    
    AdminLog.objects.create(
        admin_user=admin_user,
        action='order_status_change',
        object_type='Order',
        object_id=order.id,
        details={'old': old_status, 'new': new_status},
    )
    
    return JsonResponse({'success': True})


@admin_required
def settings_view(request):
    admin_user = request.admin_user
    if admin_user.role != 'admin':
        return render(request, 'error.html', {'message': 'Доступ запрещён'})
    
    settings_obj = Settings.get_settings()
    exchange_rates = ExchangeRate.objects.all()
    
    if request.method == 'POST':
        settings_obj.duty_limit_eur = request.POST.get('duty_limit_eur', settings_obj.duty_limit_eur)
        settings_obj.duty_rate = request.POST.get('duty_rate', settings_obj.duty_rate)
        settings_obj.vk_pay_enabled = request.POST.get('vk_pay_enabled') == 'on'
        settings_obj.updated_by = admin_user
        settings_obj.save()
        
        AdminLog.objects.create(
            admin_user=admin_user,
            action='settings_changed',
            details={'duty_limit': str(settings_obj.duty_limit_eur)},
        )
        
        return render(request, 'admin_panel/settings.html', {
            'settings': settings_obj,
            'exchange_rates': exchange_rates,
            'admin_user': admin_user,
            'message': 'Настройки обновлены',
        })
    
    return render(request, 'admin_panel/settings.html', {
        'settings': settings_obj,
        'exchange_rates': exchange_rates,
        'admin_user': admin_user,
    })
