from django.db import models

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class PromoCode(models.Model):
    class DiscountType(models.TextChoices):
        PERCENT = "percent", "Процент"
        FIXED = "fixed", "Фиксированная сумма"

    code = models.CharField(
        "Код", max_length=50, unique=True
    )
    discount_type = models.CharField(
        "Тип скидки",
        max_length=10,
        choices=DiscountType.choices,
    )
    value = models.DecimalField(
        "Размер скидки",
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
    )
    valid_from = models.DateTimeField("Действует с")
    valid_to = models.DateTimeField("Действует до")

    usage_limit = models.PositiveIntegerField(
        "Лимит использований",
        default=100,
        validators=[MinValueValidator(1)],
    )
    used_count = models.PositiveIntegerField(
        "Использовано", default=0
    )
    min_order_amount = models.DecimalField(
        "Минимальная сумма заказа",
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(Decimal("0"))
        ],
    )
    is_active = models.BooleanField(
        "Активен", default=True
    )

    class Meta:
        verbose_name = "промокод"
        verbose_name_plural = "промокоды"

        constraints = [
            models.CheckConstraint(
                condition=Q(value__gt=0),
                name="promo_value_positive",
            ),
            models.CheckConstraint(
                condition=(
                    Q(discount_type="fixed")
                    | Q(
                        discount_type="percent",
                        value__lte=100,
                    )
                ),
                name="promo_valid_discount",
            ),
            models.CheckConstraint(
                condition=Q(valid_to__gt=F("valid_from")),
                name="promo_valid_period",
            ),
            models.CheckConstraint(
                condition=Q(
                    used_count__lte=F("usage_limit"),
                    usage_limit__gte=1,
                    min_order_amount__gte=0,
                ),
                name="promo_valid_limits",
            ),
        ]

    def __str__(self):
        return self.code

    def clean(self):
        super().clean()
        self.code = self.code.strip().upper()

        if not self.code:
            raise ValidationError(
                {"code": "Введите промокод."}
            )

        if self.valid_from and self.valid_to:
            if self.valid_to <= self.valid_from:
                raise ValidationError({
                    "valid_to":
                        "Дата окончания должна быть позже начала."
                })

        if (
            self.discount_type == self.DiscountType.PERCENT
            and self.value is not None
            and self.value > 100
        ):
            raise ValidationError({
                "value": "Скидка не может превышать 100 %."
            })

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)