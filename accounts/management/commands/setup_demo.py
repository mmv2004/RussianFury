"""
Команда для создания демо-данных: пользователи всех ролей + тестовые товары и заказы.
Запуск: python manage.py setup_demo
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import VKUser, AdminUser
from catalog.models import Category, Supplier, Product
from orders.models import Order, OrderItem
from core.models import ExchangeRate, Settings
from decimal import Decimal


class Command(BaseCommand):
    help = 'Создаёт демо-данные: пользователи всех ролей, товары, заказы'

    def handle(self, *args, **kwargs):
        self.stdout.write('Создаём демо-данные...\n')

        # ─── Суперпользователь Django (только для /admin/) ───────────────
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin')
            self.stdout.write(self.style.SUCCESS('  ✓ Django суперпользователь: admin / admin'))
        else:
            self.stdout.write('  · Django суперпользователь уже существует')

        # ─── Курсы валют ──────────────────────────────────────────────────
        ExchangeRate.objects.all().delete()
        for currency, rate in [('USD', 100), ('EUR', 110), ('GBP', 120)]:
            ExchangeRate.objects.create(
                currency=currency,
                rate=Decimal(str(rate)),
                markup_percent=Decimal('5'),
            )
        self.stdout.write(self.style.SUCCESS('  ✓ Курсы валют: USD=100₽, EUR=110₽, GBP=120₽'))

        # ─── Настройки ────────────────────────────────────────────────────
        Settings.objects.all().delete()
        Settings.objects.create(duty_limit_eur=1000, duty_rate=Decimal('0.20'))
        self.stdout.write(self.style.SUCCESS('  ✓ Системные настройки созданы'))

        # ─── Категории и поставщик ────────────────────────────────────────
        Category.objects.all().delete()
        cat_electronics = Category.objects.create(name='Электроника', slug='electronics')
        cat_clothes = Category.objects.create(name='Одежда', slug='clothes')
        cat_sport = Category.objects.create(name='Спорт', slug='sport')
        self.stdout.write(self.style.SUCCESS('  ✓ Категории: Электроника, Одежда, Спорт'))

        Supplier.objects.all().delete()
        supplier_us = Supplier.objects.create(
            name='US Electronics Store',
            country='США',
            currency='USD',
            website='https://example.com',
        )
        supplier_de = Supplier.objects.create(
            name='German Fashion GmbH',
            country='Германия',
            currency='EUR',
            website='https://example.de',
        )
        self.stdout.write(self.style.SUCCESS('  ✓ Поставщики: US Electronics, German Fashion'))

        # ─── Товары ───────────────────────────────────────────────────────
        Product.objects.all().delete()
        products_data = [
            dict(name='Беспроводные наушники Sony', slug='sony-headphones',
                 category=cat_electronics, supplier=supplier_us,
                 description='Топовые наушники с шумоподавлением. Время работы 30 часов.',
                 supplier_price=Decimal('79.99'), supplier_currency='USD',
                 rub_price=Decimal('9999'), weight_kg=Decimal('0.25')),
            dict(name='USB-C кабель 2м', slug='usbc-cable-2m',
                 category=cat_electronics, supplier=supplier_us,
                 description='Быстрая зарядка 100W, передача данных 40Gbps.',
                 supplier_price=Decimal('12.99'), supplier_currency='USD',
                 rub_price=Decimal('1499'), weight_kg=Decimal('0.05')),
            dict(name='Power Bank 20000 mAh', slug='powerbank-20000',
                 category=cat_electronics, supplier=supplier_us,
                 description='Быстрая зарядка, 2 порта USB-C, 1 USB-A.',
                 supplier_price=Decimal('39.99'), supplier_currency='USD',
                 rub_price=Decimal('4999'), weight_kg=Decimal('0.45')),
            dict(name='Кроссовки Nike Air Max', slug='nike-air-max',
                 category=cat_sport, supplier=supplier_de,
                 description='Лёгкие кроссовки для бега. Размеры 36-47.',
                 supplier_price=Decimal('89.00'), supplier_currency='EUR',
                 rub_price=Decimal('11900'), weight_kg=Decimal('0.7')),
            dict(name='Футболка Adidas Originals', slug='adidas-tshirt',
                 category=cat_clothes, supplier=supplier_de,
                 description='Классическая хлопковая футболка. Размеры S-XXL.',
                 supplier_price=Decimal('34.99'), supplier_currency='EUR',
                 rub_price=Decimal('3990'), weight_kg=Decimal('0.2')),
        ]
        for p in products_data:
            Product.objects.create(is_active=True, markup_percent=Decimal('25'), **p)
        self.stdout.write(self.style.SUCCESS(f'  ✓ Товары: {len(products_data)} штук'))

        # ─── Пользователи VK (тестовые ID) ───────────────────────────────
        VKUser.objects.all().delete()
        AdminUser.objects.all().delete()

        # Клиент — обычный покупатель, никакой роли не нужно
        client = VKUser.objects.create(
            vk_id=100001,
            first_name='Иван',
            last_name='Покупателев',
            phone='+79991234567',
            city='Москва',
            address='ул. Ленина, д.1, кв.1',
        )
        self.stdout.write(self.style.SUCCESS('  ✓ Клиент: VK ID = 100001 (Иван Покупателев)'))

        # Менеджер по закупкам
        manager_vk = VKUser.objects.create(
            vk_id=100002,
            first_name='Пётр',
            last_name='Менеджеров',
        )
        AdminUser.objects.create(vk_user=manager_vk, role='manager', is_active=True)
        self.stdout.write(self.style.SUCCESS('  ✓ Менеджер: VK ID = 100002 (Пётр Менеджеров)'))

        # Логист
        logist_vk = VKUser.objects.create(
            vk_id=100003,
            first_name='Сергей',
            last_name='Логистов',
        )
        AdminUser.objects.create(vk_user=logist_vk, role='logist', is_active=True)
        self.stdout.write(self.style.SUCCESS('  ✓ Логист:   VK ID = 100003 (Сергей Логистов)'))

        # Главный администратор
        admin_vk = VKUser.objects.create(
            vk_id=100004,
            first_name='Алексей',
            last_name='Администраторов',
        )
        AdminUser.objects.create(vk_user=admin_vk, role='admin', is_active=True)
        self.stdout.write(self.style.SUCCESS('  ✓ Админ:    VK ID = 100004 (Алексей Администраторов)'))

        # ─── Тестовый заказ от клиента ────────────────────────────────────
        Order.objects.all().delete()
        product = Product.objects.get(slug='sony-headphones')
        order = Order.objects.create(
            user=client,
            status='paid',
            recipient_name='Иван Покупателев',
            recipient_phone='+79991234567',
            recipient_address='ул. Ленина, д.1, кв.1',
            recipient_city='Москва',
            recipient_postal_code='101000',
            subtotal=Decimal('9999'),
            delivery_cost=Decimal('1200'),
            total=Decimal('11199'),
        )
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            price_at_order=Decimal('9999'),
            supplier_currency='USD',
            supplier_price=Decimal('79.99'),
        )
        self.stdout.write(self.style.SUCCESS(f'  ✓ Тестовый заказ #{order.id} создан (статус: paid)'))

        # ─── Итог ─────────────────────────────────────────────────────────
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 55))
        self.stdout.write(self.style.SUCCESS('  ДЕМО-ДАННЫЕ УСПЕШНО СОЗДАНЫ!'))
        self.stdout.write(self.style.SUCCESS('=' * 55))
        self.stdout.write('')
        self.stdout.write('  Django Admin (управление через браузер):')
        self.stdout.write('    URL:    http://127.0.0.1:8000/admin/')
        self.stdout.write('    Логин:  admin')
        self.stdout.write('    Пароль: admin')
        self.stdout.write('')
        self.stdout.write('  Тестовые VK ID для входа в приложение:')
        self.stdout.write('    100001 → Клиент      (просмотр каталога, заказы)')
        self.stdout.write('    100002 → Менеджер    (управление товарами)')
        self.stdout.write('    100003 → Логист      (статусы заказов)')
        self.stdout.write('    100004 → Администратор (всё)')
        self.stdout.write('')
