from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.vk_login, name='vk_login'),
    path('me/', views.me_view, name='vk_me'),      # проверка текущей сессии
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
]
