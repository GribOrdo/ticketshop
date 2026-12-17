from django.db import models

from decimal import Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse

from catalog.models import SeatCategory
from promotions.models import PromoCode


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        CONFIRMED = "confirmed", "Подтверждён"
        DONE = "done", "Выполнен"
        CANCELLED = "cancelled", "Отменён"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Покупатель",
    )
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )

    full_name = models.CharField(
        "ФИО покупателя", max_length=150
    )
    phone = models.CharField(
        "Телефон", max_length=30
    )
    comment = models.TextField(
        "Комментарий", blank=True
    )

    promo = models.ForeignKey(
        PromoCode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    promo_code = models.CharField(
        "Промокод", max_length=50, blank=True
    )
    discount = models.DecimalField(
        "Скидка, ₽",
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    created_at = models.DateTimeField(
        "Оформлен", auto_now_add=True
    )
    updated_at = models.DateTimeField(
        "Изменён", auto_now=True
    )

    class Meta:
        verbose_name = "заказ"
        verbose_name_plural = "заказы"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(discount__gte=0),
                name="order_discount_nonnegative",
            )
        ]

    def __str__(self):
        return f"Заказ №{self.pk}"

    def get_absolute_url(self):
        return reverse("orders:detail", args=[self.pk])

    @property
    def subtotal(self):
        return sum(
            (item.total for item in self.items.all()),
            Decimal("0.00"),
        )

    @property
    def total_price(self):
        return self.subtotal - self.discount

    @property
    def can_be_cancelled(self):
        return self.status == self.Status.NEW


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        SeatCategory,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="Категория мест",
    )
    price = models.DecimalField(
        "Цена на момент заказа",
        max_digits=10,
        decimal_places=2,
    )
    quantity = models.PositiveIntegerField("Количество")

    class Meta:
        verbose_name = "позиция заказа"
        verbose_name_plural = "позиции заказа"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    price__gt=0, quantity__gt=0
                ),
                name="order_item_positive",
            ),
            models.UniqueConstraint(
                fields=["order", "product"],
                name="unique_order_seat_category",
            ),
        ]

    def __str__(self):
        return f"{self.product} × {self.quantity}"

    @property
    def total(self):
        return self.price * self.quantity
