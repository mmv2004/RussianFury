from django.contrib import admin
from .models import ExchangeRate, Settings

@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ('currency', 'rate', 'markup_percent', 'updated_at')
    list_editable = ('rate', 'markup_percent')
    readonly_fields = ('updated_at',)

@admin.register(Settings)
class SettingsAdmin(admin.ModelAdmin):
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_add_permission(self, request):
        return Settings.objects.count() < 1
