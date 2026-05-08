from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from .models import VKUser, AdminUser
import json


def _get_user_role(vk_user):
    """Возвращает роль пользователя или None, если он не admin-пользователь."""
    try:
        admin_profile = vk_user.admin_profile
        if admin_profile.is_active:
            return admin_profile.role
    except AdminUser.DoesNotExist:
        pass
    return None


@csrf_exempt
@require_http_methods(["POST"])
def vk_login(request):
    """VK Bridge вернёт данные пользователя"""
    try:
        data = json.loads(request.body)
        vk_id = data.get('vk_id')
        first_name = data.get('first_name', '')
        last_name = data.get('last_name', '')
        avatar_url = data.get('avatar_url', '')

        user, created = VKUser.objects.get_or_create(
            vk_id=vk_id,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'avatar_url': avatar_url,
            }
        )

        if not created:
            user.first_name = first_name
            user.last_name = last_name
            user.avatar_url = avatar_url
            user.save()

        role = _get_user_role(user)

        request.session['vk_id'] = vk_id
        request.session['user_name'] = user.full_name
        request.session['user_role'] = role  # None для обычного клиента

        return JsonResponse({
            'success': True,
            'user_id': user.id,
            'vk_id': vk_id,
            'name': user.full_name,
            'role': role,  # 'admin', 'manager', 'logist' или null
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@require_http_methods(["GET"])
def me_view(request):
    """
    Возвращает данные текущей сессии.
    Фронтенд проверяет этот эндпоинт перед тем, как запускать VK Bridge login,
    чтобы не делать повторный POST /accounts/login/ при каждом переходе по страницам.

    needs_profile=True означает: сессия есть, но имя пустое (пользователь
    авторизован через параметры URL, а VK Bridge ещё не вызывался).
    В этом случае JS вызовет _doVkLogin() один раз, чтобы обновить имя.
    """
    vk_id = request.session.get('vk_id')
    if not vk_id:
        return JsonResponse({'authenticated': False})

    name = request.session.get('user_name', '')
    return JsonResponse({
        'authenticated': True,
        'vk_id': vk_id,
        'name': name,
        'role': request.session.get('user_role'),
        'needs_profile': not name,  # True, если имя ещё не получено от VK Bridge
    })


def logout_view(request):
    if 'vk_id' in request.session:
        del request.session['vk_id']
    if 'user_name' in request.session:
        del request.session['user_name']
    if 'user_role' in request.session:
        del request.session['user_role']
    return redirect('catalog')


def profile_view(request):
    vk_id = request.session.get('vk_id')
    if not vk_id:
        return render(request, 'accounts/profile.html', {'error': 'Требуется авторизация'})

    try:
        user = VKUser.objects.get(vk_id=vk_id)
    except VKUser.DoesNotExist:
        return render(request, 'accounts/profile.html', {'error': 'Пользователь не найден'})

    if request.method == 'POST':
        user.phone = request.POST.get('phone', user.phone)
        user.address = request.POST.get('address', user.address)
        user.city = request.POST.get('city', user.city)
        user.save()
        return render(request, 'accounts/profile.html', {
            'user': user,
            'message': 'Профиль обновлён'
        })

    return render(request, 'accounts/profile.html', {'user': user})
