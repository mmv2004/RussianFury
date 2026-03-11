from django.db import models


class VKUser(models.Model):
    vk_id = models.BigIntegerField(unique=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    avatar_url = models.URLField(blank=True)
    
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=255, blank=True)
    
    is_blocked = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} (VK ID: {self.vk_id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class AdminUser(models.Model):
    ROLE_CHOICES = [
        ('manager', 'Менеджер по закупкам'),
        ('logist', 'Логист/Оператор'),
        ('admin', 'Главный администратор'),
    ]

    vk_user = models.OneToOneField(VKUser, on_delete=models.CASCADE, related_name='admin_profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.vk_user.full_name} ({self.get_role_display()})"

    def has_permission(self, permission):
        """Проверка наличия прав"""
        permissions = {
            'manager': ['view_products', 'edit_products', 'view_suppliers', 'view_costs'],
            'logist': ['view_orders', 'change_order_status', 'add_tracking'],
            'admin': ['all'],
        }
        
        if self.role == 'admin':
            return True
        
        return permission in permissions.get(self.role, [])


class OrderStatusHistory(models.Model):
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='status_history')
    admin_user = models.ForeignKey(AdminUser, on_delete=models.SET_NULL, null=True, blank=True)
    
    old_status = models.CharField(max_length=50, blank=True)
    new_status = models.CharField(max_length=50)
    
    comment = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.order.id}: {self.old_status} → {self.new_status}"
