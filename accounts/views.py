from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from .models import VKUser, AdminUser
import json


def get_current_vk_id(request):
    """Получить vk_id из сессии или cookie (оба варианта на случай iframe)"""
    return request.session.get('vk_id') or request.COOKIES.get('vk_id')


@csrf_exempt
@require_http_methods(["POST"])
def vk_login(request):
    """VK Bridge вернёт данные пользователя — сохраняем в сессию и cookie"""
    try:
        data = json.loads(request.body)
        vk_id = data.get('vk_id')
        first_name = data.get('first_name', '')
        last_name = data.get('last_name', '')
        avatar_url = data.get('avatar_url', '')

        if not vk_id:
            return JsonResponse({'success': False, 'error': 'vk_id is required'}, status=400)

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

        request.session['vk_id'] = vk_id
        request.session['user_name'] = user.full_name
        request.session.modified = True

        response = JsonResponse({
            'success': True,
            'user_id': user.id,
            'vk_id': vk_id,
            'name': user.full_name,
        })
        # Ставим cookie с SameSite=None чтобы работало в iframe VK
        response.set_cookie(
            'vk_id',
            str(vk_id),
            max_age=86400 * 30,
            samesite='None',
            secure=True,
            httponly=False,
        )
        return response
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def logout_view(request):
    request.session.flush()
    response = redirect('catalog')
    response.delete_cookie('vk_id')
    return response


def profile_view(request):
    vk_id = get_current_vk_id(request)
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
