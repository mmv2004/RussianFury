from django.db import models
from django.core.validators import MinValueValidator


class ExchangeRate(models.Model):
    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('JPY', 'Japanese Yen'),
    ]

    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, unique=True)
    rate = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    markup_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Дополнительная наценка %")
    
    is_manual = models.BooleanField(default=True, help_text="Ручная установка или автоматическая?")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['currency']

    def __str__(self):
        return f"{self.currency} = {self.rate} ₽"

    def get_effective_rate(self):
        """Получить эффективный курс с учетом наценки"""
        return self.rate * (1 + self.markup_percent / 100)


class Settings(models.Model):
    SINGLETON_ID = 1

    # Таможенные пошлины
    duty_limit_eur = models.DecimalField(max_digits=10, decimal_places=2, default=1000, help_text="Беспошлинный лимит в EUR")
    duty_rate = models.DecimalField(max_digits=5, decimal_places=4, default=0.20, help_text="Ставка пошлины (доля)")

    # Платежи
    vk_pay_enabled = models.BooleanField(default=True)
    
    # Доставка
    default_delivery_comment = models.TextField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey('accounts.AdminUser', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Settings"

    def __str__(self):
        return "Системные настройки"

    @classmethod
    def get_settings(cls):
        """Получить или создать единственный объект настроек"""
        obj, created = cls.objects.get_or_create(id=cls.SINGLETON_ID)
        return obj
