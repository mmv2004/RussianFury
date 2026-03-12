import hashlib
import hmac
from urllib.parse import urlencode, parse_qsl
from django.conf import settings


def verify_vk_launch_params(query_string: str) -> bool:
    """
    Проверка подписи параметров запуска VK Mini App.
    Документация: https://dev.vk.com/mini-apps/development/launch-params/sign
    """
    if not settings.VK_APP_SECRET:
        return True  # Пропускаем проверку в dev режиме

    params = dict(parse_qsl(query_string, keep_blank_values=True))
    vk_sign = params.pop('sign', None)
    
    if not vk_sign:
        return False
    
    # Оставляем только параметры начинающиеся с vk_
    vk_params = {k: v for k, v in params.items() if k.startswith('vk_')}
    
    # Сортируем и формируем строку
    sorted_params = sorted(vk_params.items())
    param_string = urlencode(sorted_params)
    
    # Считаем HMAC-SHA256
    computed_sign = hmac.new(
        settings.VK_APP_SECRET.encode('utf-8'),
        param_string.encode('utf-8'),
        hashlib.sha256
    ).digest()
    
    import base64
    computed_sign_b64 = base64.b64encode(computed_sign).decode('utf-8').rstrip('=').replace('+', '-').replace('/', '_')
    
    return hmac.compare_digest(computed_sign_b64, vk_sign)


def parse_vk_launch_params(query_string: str) -> dict:
    """
    Разбор параметров запуска VK Mini App.
    Возвращает словарь с vk_user_id, vk_platform и другими параметрами.
    """
    params = dict(parse_qsl(query_string, keep_blank_values=True))
    return {k: v for k, v in params.items() if k.startswith('vk_')}
