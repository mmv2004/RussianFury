from django.contrib import admin
from .models import VKUser, AdminUser, OrderStatusHistory

@admin.register(VKUser)
class VKUserAdmin(admin.ModelAdmin):
    list_display = ('vk_id', 'full_name', 'phone', 'is_blocked')
    list_filter = ('is_blocked', 'created_at')
    search_fields = ('first_name', 'last_name', 'vk_id')

@admin.register(AdminUser)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ('vk_user', 'role', 'is_active', 'created_at')
    list_filter = ('role', 'is_active')
    search_fields = ('vk_user__first_name', 'vk_user__last_name')
