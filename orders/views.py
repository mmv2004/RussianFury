from django.db.models import F
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from datetime import datetime, timedelta
from .models import Order, OrderItem, CartSession, CartItem
from catalog.models import Product, Tariff
from accounts.models import VKUser, OrderStatusHistory
from core.models import Settings, ExchangeRate
from decimal import Decimal
import json


def get_or_create_cart(request):
    """Получить или создать корзину для сессии"""
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    expires_at = datetime.now() + timedelta(days=30)
    cart, _ = CartSession.objects.get_or_create(
        session_key=session_key,
        defaults={'expires_at': expires_at}
    )
    return cart


def cart_view(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product')
    
    total = sum(item.product.rub_price * item.quantity for item in items)
    
    return render(request, 'orders/cart.html', {
        'items': items,
        'total': total,
        'cart': cart,
    })


@require_http_methods(["POST"])
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 0
    if not 1 <= quantity <= 100:
        return JsonResponse({'error': 'Количество должно быть от 1 до 100'}, status=400)

    cart = get_or_create_cart(request)
    with transaction.atomic():
        item, created = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={'quantity': quantity}
        )
        if not created:
            changed = CartItem.objects.filter(
                pk=item.pk, quantity__lte=100 - quantity
            ).update(quantity=F('quantity') + quantity)
            if not changed:
                return JsonResponse({'error': 'В корзине допускается до 100 единиц товара'}, status=400)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': cart.items.count()})
    
    return redirect('cart')


@require_http_methods(["POST"])
def remove_from_cart(request, product_id):
    cart = get_or_create_cart(request)
    CartItem.objects.filter(cart=cart, product_id=product_id).delete()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    
    return redirect('cart')


def checkout_view(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product')
    
    if not items.exists():
        return redirect('cart')
    
    if request.method == 'POST':
        # Получить данные пользователя
        vk_id = request.POST.get('vk_id')
        if not vk_id:
            return render(request, 'orders/checkout.html', {
                'error': 'Требуется авторизация через VK'
            })
        
        try:
            user = VKUser.objects.get(vk_id=vk_id)
        except VKUser.DoesNotExist:
            return render(request, 'orders/checkout.html', {
                'error': 'Пользователь не найден'
            })
        
        # Создать заказ
        subtotal = sum(item.product.rub_price * item.quantity for item in items)
        
        # Рассчитать доставку
        delivery_cost = Decimal('0')
        supplier_id = items.first().product.supplier_id
        if supplier_id and 'tariff_id' in request.POST:
            try:
                tariff = Tariff.objects.get(id=request.POST['tariff_id'])
                total_weight = sum(item.product.weight_kg * item.quantity for item in items)
                delivery_cost = Decimal(str(tariff.calculate_delivery_cost(float(total_weight))))
            except Tariff.DoesNotExist:
                pass
        
        # Проверка таможни
        settings = Settings.get_settings()
        duty_estimated = Decimal('0')
        is_duty_warning = False
        
        if subtotal > Decimal(str(settings.duty_limit_eur * 100)):
            duty_estimated = (subtotal * Decimal(str(settings.duty_rate))).quantize(Decimal('0.01'))
            is_duty_warning = True
        
        total = subtotal + delivery_cost + duty_estimated
        
        order = Order.objects.create(
            user=user,
            recipient_name=request.POST.get('recipient_name', user.full_name),
            recipient_phone=request.POST.get('recipient_phone', user.phone),
            recipient_address=request.POST.get('recipient_address', user.address),
            recipient_city=request.POST.get('recipient_city', user.city),
            recipient_postal_code=request.POST.get('postal_code', ''),
            subtotal=subtotal,
            delivery_cost=delivery_cost,
            duty_estimated=duty_estimated,
            total=total,
            is_duty_warning_shown=is_duty_warning,
            user_notes=request.POST.get('notes', ''),
        )
        
        # Создать OrderItems
        for cart_item in items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price_at_order=cart_item.product.rub_price,
                supplier_currency=cart_item.product.supplier_currency,
                supplier_price=cart_item.product.supplier_price,
            )
        
        # Очистить корзину
        cart.items.all().delete()
        
        return redirect('order_detail', order_id=order.id)
    
    # GET request
    items = cart.items.select_related('product')
    subtotal = sum(item.product.rub_price * item.quantity for item in items)
    
    # Получить тарифы доставки
    suppliers = set(item.product.supplier for item in items if item.product.supplier)
    tariffs = {}
    for supplier in suppliers:
        tariffs[supplier.id] = supplier.tariffs.filter(is_active=True)
    
    return render(request, 'orders/checkout.html', {
        'items': items,
        'subtotal': subtotal,
        'tariffs': tariffs,
    })


def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    items = order.items.select_related('product')
    status_history = order.status_history.select_related('admin_user__vk_user').all()
    
    return render(request, 'orders/order_detail.html', {
        'order': order,
        'items': items,
        'status_history': status_history,
    })


@require_http_methods(["POST"])
def payment_success(request):
    """
    VK Pay колбек — вызывается после успешной оплаты через VK Bridge.
    Меняем статус заказа с 'new' на 'paid'.
    """
    try:
        data = json.loads(request.body)
        order_id = data.get('order_id')
        status = data.get('status')

        if not order_id:
            return JsonResponse({'success': False, 'error': 'order_id required'}, status=400)

        order = get_object_or_404(Order, id=order_id)

        if status == 'paid' and order.status == 'new':
            old_status = order.status
            order.status = 'paid'
            order.save()

            # Логируем смену статуса
            OrderStatusHistory.objects.create(
                order=order,
                old_status=old_status,
                new_status='paid',
                comment='Оплачен через VK Pay',
            )

        return JsonResponse({'success': True, 'order_status': order.status})

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def my_orders(request):
    vk_id = request.GET.get('vk_id')
    if not vk_id:
        return render(request, 'orders/my_orders.html', {'error': 'Требуется авторизация'})
    
    try:
        user = VKUser.objects.get(vk_id=vk_id)
    except VKUser.DoesNotExist:
        return render(request, 'orders/my_orders.html', {'error': 'Пользователь не найден'})
    
    orders = user.orders.all().prefetch_related('items')
    
    return render(request, 'orders/my_orders.html', {
        'orders': orders,
        'user': user,
    })
