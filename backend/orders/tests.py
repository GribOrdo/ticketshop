from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Category, Venue, Event, SeatCategory
from promotions.models import PromoCode

from .models import Order


ORDER_DATA = {
    "full_name": "Иван Иванов",
    "phone": "+7 900 000-00-00",
}


class CheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.buyer = User.objects.create_user(
            username="buyer",
            password="test-pass-123",
        )

        cls.other = User.objects.create_user(
            username="other",
            password="test-pass-123",
        )

        category = Category.objects.create(
            name="Концерты",
            slug="concerts",
        )

        venue = Venue.objects.create(
            name="Тестовая площадка",
            address="Тестовый адрес",
        )

        cls.event = Event.objects.create(
            category=category,
            venue=venue,
            name="Тестовый концерт",
            slug="test-concert",
            starts_at=timezone.now() + timedelta(days=5),
        )

        cls.standard = SeatCategory.objects.create(
            event=cls.event,
            name="Стандарт",
            price=Decimal("1000"),
            stock=10,
        )

        cls.vip = SeatCategory.objects.create(
            event=cls.event,
            name="VIP",
            price=Decimal("3000"),
            stock=5,
        )

        cls.promo = PromoCode.objects.create(
            code="SALE10",
            discount_type="percent",
            value=Decimal("10"),
            valid_from=timezone.now() - timedelta(days=1),
            valid_to=timezone.now() + timedelta(days=1),
            usage_limit=1,
            min_order_amount=0,
        )

    def add_ticket(self, product, quantity):
        return self.client.post(
            reverse("cart:add", args=[product.pk]),
            {"quantity": quantity},
        )

    def checkout(self):
        return self.client.post(
            reverse("orders:checkout"),
            ORDER_DATA,
        )

    def apply_promo(self):
        return self.client.post(
            reverse("promotions:apply"),
            {"code": self.promo.code},
        )

    def test_checkout_requires_login(self):
        self.add_ticket(self.standard, 1)

        response = self.checkout()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith(reverse("login"))
        )
        self.assertFalse(Order.objects.exists())

    def test_cart_quantity_limited_by_stock(self):
        self.add_ticket(self.vip, 20)

        self.assertEqual(
            self.client.session["cart"][
                str(self.vip.pk)
            ],
            5,
        )

    def test_checkout_decreases_stock(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)
        self.checkout()

        order = Order.objects.get(user=self.buyer)

        self.standard.refresh_from_db()

        self.assertEqual(self.standard.stock, 8)
        self.assertEqual(
            order.total_price, Decimal("2000")
        )
        self.assertEqual(self.client.session["cart"], {})

    def test_price_snapshot(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 1)
        self.checkout()

        SeatCategory.objects.filter(
            pk=self.standard.pk
        ).update(price=2000)

        order = Order.objects.get()

        self.assertEqual(
            order.items.get().price,
            Decimal("1000"),
        )

    def test_more_than_six_tickets_for_event(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 4)
        self.add_ticket(self.vip, 3)

        response = self.checkout()

        self.assertRedirects(
            response, reverse("cart:detail")
        )
        self.assertFalse(Order.objects.exists())

        self.standard.refresh_from_db()
        self.vip.refresh_from_db()

        self.assertEqual(self.standard.stock, 10)
        self.assertEqual(self.vip.stock, 5)

    def test_exactly_six_tickets_allowed(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 4)
        self.add_ticket(self.vip, 2)

        self.checkout()

        self.assertTrue(
            Order.objects.filter(
                user=self.buyer
            ).exists()
        )

    def test_event_started_after_adding_to_cart(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)

        Event.objects.filter(
            pk=self.event.pk
        ).update(
            starts_at=timezone.now() - timedelta(hours=1)
        )

        response = self.checkout()

        self.assertRedirects(
            response, reverse("cart:detail")
        )

        self.assertFalse(Order.objects.exists())

    def test_out_of_stock_prevents_order(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)
        self.add_ticket(self.vip, 2)

        SeatCategory.objects.filter(
            pk=self.vip.pk
        ).update(stock=1)

        self.checkout()

        self.assertFalse(Order.objects.exists())

        self.standard.refresh_from_db()
        self.vip.refresh_from_db()

        self.assertEqual(self.standard.stock, 10)
        self.assertEqual(self.vip.stock, 1)

    def test_promo_applied_successfully(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)
        self.apply_promo()

        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count, 0)

        self.checkout()

        order = Order.objects.get()

        self.assertEqual(order.promo_code, "SALE10")
        self.assertEqual(
            order.discount, Decimal("200")
        )
        self.assertEqual(
            order.total_price, Decimal("1800")
        )

        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count, 1)

    def test_promo_limit_rechecked_at_checkout(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)
        self.apply_promo()

        PromoCode.objects.filter(
            pk=self.promo.pk
        ).update(used_count=1)

        self.checkout()

        self.assertFalse(Order.objects.exists())

        self.standard.refresh_from_db()
        self.assertEqual(self.standard.stock, 10)

        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count, 1)

    def test_promo_not_consumed_on_failed_order(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 7)
        self.apply_promo()
        self.checkout()

        self.assertFalse(Order.objects.exists())

        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count, 0)

    def test_cancel_returns_places(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)
        self.checkout()

        order = Order.objects.get()

        self.client.post(
            reverse("orders:cancel", args=[order.pk])
        )

        order.refresh_from_db()
        self.standard.refresh_from_db()

        self.assertEqual(
            order.status, Order.Status.CANCELLED
        )
        self.assertEqual(self.standard.stock, 10)

    def test_repeated_cancel_does_not_restore_twice(self):
        self.client.force_login(self.buyer)

        self.add_ticket(self.standard, 2)
        self.checkout()

        order = Order.objects.get()
        url = reverse("orders:cancel", args=[order.pk])

        self.client.post(url)
        self.client.post(url)

        self.standard.refresh_from_db()

        self.assertEqual(self.standard.stock, 10)

    def test_foreign_order_is_hidden(self):
        order = Order.objects.create(
            user=self.buyer,
            **ORDER_DATA,
        )

        self.client.force_login(self.other)

        response = self.client.get(
            order.get_absolute_url()
        )

        self.assertEqual(response.status_code, 404)

    def test_foreign_order_cannot_be_cancelled(self):
        order = Order.objects.create(
            user=self.buyer,
            **ORDER_DATA,
        )

        self.client.force_login(self.other)

        response = self.client.post(
            reverse("orders:cancel", args=[order.pk])
        )

        self.assertEqual(response.status_code, 404)

        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.NEW)
