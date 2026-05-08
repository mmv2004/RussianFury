from django.conf import settings


def vk_settings(request):
    """Передаём VK App ID и роль текущего пользователя в каждый шаблон."""
    role = request.session.get('user_role') if hasattr(request, 'session') else None
    return {
        'vk_app_id': settings.VK_APP_ID,
        'vk_user_role': role,            # 'admin', 'manager', 'logist' или None
        'vk_is_admin': role == 'admin',
        'vk_is_manager': role in ('admin', 'manager'),
        'vk_is_logist': role in ('admin', 'logist'),
        'vk_is_staff': role is not None,  # True для любого сотрудника
    }
