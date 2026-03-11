from django.contrib import admin
from .models import AdminLog

@admin.register(AdminLog)
class AdminLogAdmin(admin.ModelAdmin):
    list_display = ('admin_user', 'action', 'object_str', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('admin_user__vk_user__first_name', 'admin_user__vk_user__last_name')
    readonly_fields = ('created_at',)
