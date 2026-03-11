from django.db import models
from django.core.validators import MinValueValidator
from PIL import Image
import os


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Supplier(models.Model):
    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('JPY', 'Japanese Yen'),
    ]

    name = models.CharField(max_length=255)
    country = models.CharField(max_length=255)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='USD')
    website = models.URLField(blank=True)
    contact_email = models.EmailField(blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.country})"


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    supplier_sku = models.CharField(max_length=100, blank=True)
    
    # Цены
    supplier_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    supplier_currency = models.CharField(max_length=3, default='USD')
    markup_percent = models.DecimalField(max_digits=5, decimal_places=2, default=20.0, help_text="Наценка в процентах")
    rub_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Размеры и вес
    weight_kg = models.DecimalField(max_digits=8, decimal_places=3, default=0.5)
    width_cm = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    height_cm = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    depth_cm = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    
    # Изображения
    image = models.ImageField(upload_to='products/%Y/%m/', blank=True, null=True)
    image_url = models.URLField(blank=True)
    
    is_active = models.BooleanField(default=True)
    stock_count = models.PositiveIntegerField(default=999, help_text="Примерное количество на складе")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """Сжимаем изображение при сохранении"""
        super().save(*args, **kwargs)
        
        if self.image:
            img_path = self.image.path
            try:
                img = Image.open(img_path)
                if img.height > 800 or img.width > 800:
                    img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                    img.save(img_path, quality=85, optimize=True)
            except Exception:
                pass


class Tariff(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='tariffs')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    base_cost = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    cost_per_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    base_weight_threshold = models.DecimalField(max_digits=8, decimal_places=3, default=0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['supplier', 'name']

    def __str__(self):
        return f"{self.supplier.name} - {self.name}"

    def calculate_delivery_cost(self, weight_kg):
        """Расчет стоимости доставки"""
        if weight_kg <= self.base_weight_threshold:
            return self.base_cost
        excess_weight = weight_kg - self.base_weight_threshold
        return self.base_cost + (excess_weight * self.cost_per_kg)
