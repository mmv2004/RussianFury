from django.http import JsonResponse
from .models import ExchangeRate


def exchange_rates_api(request):
    rates = ExchangeRate.objects.all().values('currency', 'rate', 'markup_percent')
    return JsonResponse(list(rates), safe=False)
