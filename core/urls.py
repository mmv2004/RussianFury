from django.urls import path
from . import views

urlpatterns = [
    path('exchange-rates/', views.exchange_rates_api, name='exchange_rates_api'),
]
