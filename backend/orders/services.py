from collections import defaultdict
from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from catalog.models import SeatCategory
from promotions.models import PromoCode
from promotions.services import (
    PromoError,
    validate_promo,
    calculate_discount,
)

from .models import Order, OrderItem


MAX_TICKETS_PER_EVENT = 6

TRANSITIONS = {
    Order.Status.NEW: [Order.Status.CONFIRMED, Order.Status.CANCELLED],
    Order.Status.CONFIRMED: [Order.Status.DONE, Order.Status.CANCELLED],
    Order.Status.DONE: [],
    Order.Status.CANCELLED: [],
}


class OrderError(Exception):
    """Заказ не может быть оформлен."""


@transaction.atomic
def place_order(user, order_data, cart_items, promo_code=""):
    if not cart_items:
        raise OrderError("Корзина пуста.")

    product_ids = [int(pk) for pk in cart_items]

    products = (
        SeatCategory.objects
        .select_for_update()
        .select_related("event")
        .in_bulk(product_ids)
    )

    event_quantities = defaultdict(int)
    subtotal = Decimal("0.00")
    prepared_items = []
    now = timezone.now()

    # Проверяем все позиции корзины.
    for key, quantity in cart_items.items():
        product = products.get(int(key))

        if product is None:
            raise OrderError(
                "Одна из категорий мест больше недоступна."
            )

        if quantity <= 0:
            raise OrderError("Некорректное количество билетов.")

        event = product.event

        if not event.is_active:
            raise OrderError(
                f"Продажа билетов на «{event.name}» закрыта."
            )

        if event.starts_at <= now:
            raise OrderError(
                f"Мероприятие «{event.name}» уже началось."
            )

        if product.stock < quantity:
            raise OrderError(
                f"Для «{event.name}», категория "
                f"«{product.name}», доступно "
                f"только {product.stock} мест."
            )

        # Суммируем билеты по мероприятию,
        # а не по категории мест.
        event_quantities[event.pk] += quantity

        if (
            event_quantities[event.pk]
            > MAX_TICKETS_PER_EVENT
        ):
            raise OrderError(
                f"На мероприятие «{event.name}» "
                f"можно купить не более "
                f"{MAX_TICKETS_PER_EVENT} билетов "
                "в одном заказе."
            )

        subtotal += product.price * quantity

        prepared_items.append((product, quantity))

    # Повторно проверяем промокод внутри транзакции.
    promo = None
    discount = Decimal("0.00")

    if promo_code:
        promo = validate_promo(
            promo_code,
            subtotal,
            lock=True,
        )

        discount = calculate_discount(promo, subtotal)

    # Создаём заказ.
    order = Order.objects.create(user=user, promo=promo,
        promo_code=promo.code if promo else "", discount=discount, **order_data)

    # Сохраняем позиции и списываем места.
    for product, quantity in prepared_items:
        OrderItem.objects.create(
            order=order,
            product=product,
            price=product.price,
            quantity=quantity,
        )

        updated = SeatCategory.objects.filter(
            pk=product.pk,
            stock__gte=quantity,
        ).update(
            stock=F("stock") - quantity
        )

        if updated != 1:
            raise OrderError(
                "Количество свободных мест изменилось. "
                "Проверьте корзину."
            )

    # Увеличиваем счётчик использования промокода.
    if promo:
        updated = PromoCode.objects.filter(
            pk=promo.pk,
            used_count__lt=F("usage_limit"),
        ).update(
            used_count=F("used_count") + 1
        )

        if updated != 1:
            raise PromoError(
                "Лимит использований промокода исчерпан."
            )

    return order


@transaction.atomic
def cancel_order(order, manager=False):
    allowed_statuses = [Order.Status.NEW]

    if manager:
        allowed_statuses.append(Order.Status.CONFIRMED)

    updated = Order.objects.filter(
        pk=order.pk,
        status__in=allowed_statuses,
    ).update(
        status=Order.Status.CANCELLED,
        updated_at=timezone.now(),
    )

    if updated != 1:
        raise OrderError(
            "Заказ в данном статусе отменить нельзя."
        )

    for item in order.items.all():
        SeatCategory.objects.filter(
            pk=item.product_id
        ).update(
            stock=F("stock") + item.quantity
        )

    order.refresh_from_db()

@transaction.atomic
def change_status(order, target):
    locked = Order.objects.select_for_update().get(pk=order.pk)
    if target not in TRANSITIONS.get(locked.status, []):
        raise OrderError("Такой переход статуса недопустим.")
    if target == Order.Status.CANCELLED:
        cancel_order(locked, manager=True)
        return locked
    if Order.objects.filter(pk=locked.pk, status=locked.status).update(
        status=target, updated_at=timezone.now()
    ) != 1:
        raise OrderError("Статус изменился. Обновите страницу.")
    locked.refresh_from_db()
    return locked
