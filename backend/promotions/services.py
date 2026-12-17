from decimal import Decimal, ROUND_HALF_UP

from django.utils import timezone

from .models import PromoCode


class PromoError(Exception):
    """Промокод нельзя применить."""


def validate_promo(code, subtotal, lock=False):
    code = code.strip().upper()

    queryset = PromoCode.objects.all()

    if lock:
        queryset = queryset.select_for_update()

    promo = queryset.filter(code=code).first()

    if promo is None:
        raise PromoError("Промокод не найден.")

    if not promo.is_active:
        raise PromoError("Промокод неактивен.")

    now = timezone.now()

    if now < promo.valid_from:
        raise PromoError(
            "Срок действия промокода ещё не начался."
        )

    if now >= promo.valid_to:
        raise PromoError(
            "Срок действия промокода истёк."
        )

    if promo.used_count >= promo.usage_limit:
        raise PromoError(
            "Лимит использований промокода исчерпан."
        )

    if subtotal < promo.min_order_amount:
        raise PromoError(
            f"Минимальная сумма заказа для промокода: "
            f"{promo.min_order_amount} ₽."
        )

    return promo


def calculate_discount(promo, subtotal):
    if promo.discount_type == PromoCode.DiscountType.PERCENT:
        discount = (
            subtotal * promo.value / Decimal("100")
        )
    else:
        discount = promo.value

    discount = discount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    return min(discount, subtotal)


def preview_discount(code, subtotal):
    if not code:
        return Decimal("0.00"), ""

    try:
        promo = validate_promo(code, subtotal)

        return (
            calculate_discount(promo, subtotal),
            "",
        )
    except PromoError as error:
        return Decimal("0.00"), str(error)