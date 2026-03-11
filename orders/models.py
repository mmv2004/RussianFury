from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('paid', 'Оплачен'),
        ('purchasing', 'В закупке'),
        ('delivery_to_rf', 'В доставке в РФ'),
        ('customs', 'На таможне'),
        ('in_rf', 'В РФ'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]

    user = models.ForeignKey('accounts.VKUser', on_delete=models.CASCADE, related_name='orders')
    
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new')
    
    # Адрес доставки
    recipient_name = models.CharField(max_length=255)
    recipient_phone = models.CharField(max_length=20)
    recipient_address = models.TextField()
    recipient_city = models.CharField(max_length=255)
    recipient_postal_code = models.CharField(max_length=20, blank=True)
    
    # Финансы
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    duty_estimated = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Отслеживание
    tracking_number = models.CharField(max_length=100, blank=True)
    
    # Комментарии
    admin_notes = models.TextField(blank=True)
    user_notes = models.TextField(blank=True)
    
    is_duty_warning_shown = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ #{self.id} - {self.user.full_name}"

    def get_total_weight(self):
        """Общий вес заказа"""
        return sum(item.product.weight_kg * item.quantity for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('catalog.Product', on_delete=models.SET_NULL, null=True)
    
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    
    # Сохраняем цену в момент заказа
    price_at_order = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Дополнительно
    supplier_currency = models.CharField(max_length=3, blank=True)
    supplier_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    @property
    def subtotal(self):
        return self.price_at_order * self.quantity


class CartSession(models.Model):
    """Временная корзина для неавторизованных пользователей (если нужна)"""
    session_key = models.CharField(max_length=40, unique=True)
    user = models.ForeignKey('accounts.VKUser', on_delete=models.CASCADE, null=True, blank=True, related_name='cart_sessions')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()

    def __str__(self):
        return f"Cart {self.session_key}"


class CartItem(models.Model):
    cart = models.ForeignKey(CartSession, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('catalog.Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"
