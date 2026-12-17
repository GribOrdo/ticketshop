from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from .models import PromoCode
from .services import (
    PromoError,
    calculate_discount,
    validate_promo,
)


class PromoTests(TestCase):
    def setUp(self):
        self.promo = PromoCode.objects.create(
            code="TEST",
            discount_type="fixed",
            value=Decimal("500"),
            valid_from=timezone.now() - timedelta(days=1),
            valid_to=timezone.now() + timedelta(days=1),
            usage_limit=10,
            min_order_amount=Decimal("1000"),
        )

    def test_expired_promo(self):
        self.promo.valid_to = timezone.now() - timedelta(hours=1)
        self.promo.save()

        with self.assertRaisesMessage(
            PromoError, "Срок действия промокода истёк."
        ):
            validate_promo("TEST", Decimal("2000"))

    def test_minimum_order_amount(self):
        with self.assertRaisesMessage(
            PromoError, "Минимальная сумма заказа"
        ):
            validate_promo("TEST", Decimal("500"))

    def test_inactive_promo(self):
        self.promo.is_active = False
        self.promo.save()

        with self.assertRaisesMessage(
            PromoError, "Промокод неактивен."
        ):
            validate_promo("TEST", Decimal("2000"))

    def test_discount_cannot_exceed_total(self):
        discount = calculate_discount(
            self.promo, Decimal("100")
        )

        self.assertEqual(discount, Decimal("100"))

    def test_fixed_discount(self):
        discount = calculate_discount(
            self.promo, Decimal("2000")
        )

        self.assertEqual(discount, Decimal("500"))

    def test_case_insensitive_code(self):
        promo = validate_promo(
            "test", Decimal("2000")
        )

        self.assertEqual(promo.pk, self.promo.pk)

    def test_unknown_promo(self):
        with self.assertRaisesMessage(
            PromoError, "Промокод не найден."
        ):
            validate_promo(
                "UNKNOWN", Decimal("2000")
            )
