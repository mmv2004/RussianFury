from django.db import models
from django.contrib.contenttypes.models import ContentType


class AdminLog(models.Model):
    ACTION_CHOICES = [
        ('product_create', 'Создание товара'),
        ('product_update', 'Изменение товара'),
        ('product_delete', 'Удаление товара'),
        ('order_status_change', 'Смена статуса заказа'),
        ('tracking_added', 'Добавлен трек-номер'),
        ('admin_created', 'Создан администратор'),
        ('admin_deleted', 'Удален администратор'),
        ('settings_changed', 'Изменены настройки'),
        ('exchange_rate_updated', 'Обновлен курс валют'),
    ]

    admin_user = models.ForeignKey('accounts.AdminUser', on_delete=models.SET_NULL, null=True, related_name='logs')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    
    object_type = models.CharField(max_length=50, blank=True)
    object_id = models.BigIntegerField(blank=True, null=True)
    object_str = models.CharField(max_length=255, blank=True)
    
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['action']),
        ]

    def __str__(self):
        return f"{self.admin_user} - {self.get_action_display()}"
