from django.conf import settings


def vk_settings(request):
    """Передаём VK App ID в каждый шаблон"""
    return {
        'vk_app_id': settings.VK_APP_ID,
    }
