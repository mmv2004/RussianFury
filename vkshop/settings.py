import os
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-pmsg#d=ok56^##!eabv-4^*xx(&x7pmy#g#-p01f^iov#^v36m')

DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'crispy_forms',
    'crispy_bootstrap5',
    'catalog',
    'orders',
    'accounts',
    'admin_panel',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    # XFrameOptionsMiddleware убран — VK Mini App грузится внутри iframe vk.com
    # Авторизация через параметры запуска VK (vk_user_id в URL).
    # Решает проблему Chrome/Edge, где кросс-сайтовые куки vk.com блокируются.
    # 'vkshop.vk_middleware.VKLaunchParamsMiddleware',
]

ROOT_URLCONF = 'vkshop.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
                'core.context_processors.vk_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'vkshop.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

VK_APP_ID = config('VK_APP_ID', default='')
VK_APP_SECRET = config('VK_APP_SECRET', default='')

BEQUEST_DUTY_LIMIT_EUR = config('BEQUEST_DUTY_LIMIT_EUR', default=1000, cast=int)
BEQUEST_DUTY_RATE = config('BEQUEST_DUTY_RATE', default=0.20, cast=float)

EXCHANGE_RATE_USD = config('EXCHANGE_RATE_USD', default=100.0, cast=float)
EXCHANGE_RATE_EUR = config('EXCHANGE_RATE_EUR', default=110.0, cast=float)

# Для работы в iframe VK Mini App: куки должны иметь SameSite=None и Secure=True.
# Без этого Chrome / Edge блокируют сессионные куки при кросс-сайтовом запросе.
# В разработке через ngrok (https) это тоже работает, т.к. ngrok — это HTTPS.
SESSION_COOKIE_SAMESITE = 'None'
SESSION_COOKIE_SECURE = True

CSRF_COOKIE_SAMESITE = 'None'
CSRF_COOKIE_SECURE = True

SECURE_SSL_REDIRECT = False

# Доверяем CSRF запросам из VK (для VK Bridge fetch запросов)
CSRF_TRUSTED_ORIGINS = [
    'https://*.vk.com',
    'https://*.vk-apps.com',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]
