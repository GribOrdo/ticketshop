from django.db import models

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(
        "Название", max_length=100, unique=True
    )
    slug = models.SlugField(
        "Адрес", max_length=100, unique=True
    )
    description = models.TextField("Описание", blank=True)

    class Meta:
        verbose_name = "категория мероприятий"
        verbose_name_plural = "категории мероприятий"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse(
            "catalog:product_list_by_category",
            args=[self.slug],
        )


class Venue(models.Model):
    name = models.CharField(
        "Название площадки", max_length=200, unique=True
    )
    address = models.CharField("Адрес", max_length=300)

    class Meta:
        verbose_name = "площадка"
        verbose_name_plural = "площадки"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="events",
        verbose_name="Категория",
    )
    venue = models.ForeignKey(
        Venue,
        on_delete=models.PROTECT,
        related_name="events",
        verbose_name="Площадка",
    )
    name = models.CharField(
        "Название мероприятия", max_length=200
    )
    slug = models.SlugField(
        "Адрес", max_length=200, unique=True
    )
    description = models.TextField("Описание", blank=True)
    starts_at = models.DateTimeField("Дата и время")
    image = models.ImageField(
        "Афиша", upload_to="events/", blank=True
    )
    is_active = models.BooleanField(
        "Показывать в афише", default=True
    )
    search_index = models.TextField(
        editable=False, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "мероприятие"
        verbose_name_plural = "мероприятия"
        ordering = ["starts_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.search_index = (
            f"{self.name} {self.description}".lower()
        )
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse(
            "catalog:product_detail", args=[self.slug]
        )

    @property
    def available(self):
        return (
            self.is_active
            and self.starts_at > timezone.now()
        )


class SeatCategory(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.PROTECT,
        related_name="seat_categories",
        verbose_name="Мероприятие",
    )
    name = models.CharField(
        "Категория мест", max_length=100
    )
    price = models.DecimalField(
        "Цена билета, ₽",
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
    )
    old_price = models.DecimalField(
        "Старая цена, ₽", max_digits=10, decimal_places=2,
        null=True, blank=True,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    stock = models.PositiveIntegerField(
        "Свободных мест", default=0
    )

    class Meta:
        verbose_name = "категория мест"
        verbose_name_plural = "категории мест"
        ordering = ["price"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0),
                name="seat_price_positive",
            ),
            models.UniqueConstraint(
                fields=["event", "name"],
                name="unique_event_seat_category",
            ),
        ]

    def __str__(self):
        return f"{self.event.name} — {self.name}"

    def get_absolute_url(self):
        return self.event.get_absolute_url()

    @property
    def in_stock(self):
        return self.stock > 0 and self.event.available