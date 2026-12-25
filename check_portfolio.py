"""Isolated regression tests. No production settings, migrations or external services."""

from unittest.mock import patch
import django
from django.conf import settings

APPS = ["catalog", "accounts", "core", "orders"]
settings.configure(
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", *APPS],
    DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    MIGRATION_MODULES={name: None for name in APPS},
    SECRET_KEY="isolated-tests-only",
    USE_TZ=True,
    TIME_ZONE="UTC",
    DEFAULT_AUTO_FIELD="django.db.models.AutoField",
)
django.setup()
from django.test import TestCase, RequestFactory
from django.test.runner import DiscoverRunner
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

from orders import views
from orders.models import CartSession, CartItem
from catalog.models import Product, Category


class Basket(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Demo",
            category=Category.objects.create(name="Gear"),
            supplier_price=50,
            rub_price=90,
        )
        self.cart = CartSession.objects.create(
            session_key="demo", expires_at=timezone.now() + timedelta(days=1)
        )

    def add(self, qty):
        req = RequestFactory().post(
            "/", {"quantity": qty}, HTTP_X_REQUESTED_WITH="XMLHttpRequest"
        )
        with patch.object(views, "get_or_create_cart", return_value=self.cart):
            return views.add_to_cart(req, self.product.pk).status_code

    def test_bounds(self):
        for qty in ["abc", 0, -1, 101]:
            self.assertEqual(self.add(qty), 400)
        self.assertFalse(CartItem.objects.exists())

    def test_total(self):
        self.assertEqual(self.add(99), 200)
        self.assertEqual(self.add(1), 200)
        self.assertEqual(self.add(1), 400)
        self.assertEqual(CartItem.objects.get().quantity, 100)


if __name__ == "__main__":
    print("Django", django.get_version())
    raise SystemExit(bool(DiscoverRunner(verbosity=1).run_tests(["__main__"])))
