from datetime import timedelta
from decimal import Decimal
from io import BytesIO

from PIL import Image, ImageDraw

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Category, Venue, Event, SeatCategory
from promotions.models import PromoCode


class Command(BaseCommand):
    help = "Создание демонстрационных данных"

    def add_arguments(self, parser):
        parser.add_argument("--refresh-dates", action="store_true",
                            help="Обновить даты существующих демонстрационных событий и действующих промокодов.")

    def handle(self, *args, **options):
        categories = []

        for name, slug in [
            ("Концерты", "concerts"),
            ("Театр", "theatre"),
            ("Выставки", "exhibitions"),
            ("Спорт", "sport"),
        ]:
            category, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={"name": name},
            )
            categories.append(category)

        venues = []

        for name, address in [
            ("Концертный зал Сибирь", "ул. Ленина, 10"),
            ("Городской театр", "ул. Мира, 15"),
            ("Выставочный центр", "ул. Центральная, 25"),
            ("Спортивная арена", "ул. Спортивная, 8"),
        ]:
            venue, _ = Venue.objects.get_or_create(
                name=name,
                defaults={"address": address},
            )
            venues.append(venue)

        titles = [
            "Вечер джаза",
            "Гамлет",
            "Мир фотографии",
            "Баскетбольный турнир",
            "Рок-фестиваль",
            "Ревизор",
            "Современное искусство",
            "Волейбольный матч",
            "Симфонический концерт",
            "Ромео и Джульетта",
            "Выставка технологий",
            "Турнир по теннису",
            "Акустический вечер",
            "Театральная премьера",
            "История города",
            "Футбольный матч",
            "Музыкальный фестиваль",
            "Комедийный спектакль",
            "Космос и наука",
            "Спортивный фестиваль",
        ]

        now = timezone.now()

        for i, title in enumerate(titles):
            event, _ = Event.objects.get_or_create(
                slug=f"event-{i + 1}",
                defaults={
                    "name": title,
                    "category": categories[i % 4],
                    "venue": venues[i % 4],
                    "starts_at": now + timedelta(days=i + 1),
                    "description": (
                        f"{title}. Приглашаем посетить мероприятие."
                    ),
                    "is_active": True,
                },
            )

            if options["refresh_dates"] and event.starts_at <= now:
                event.starts_at = now + timedelta(days=i + 1)
                event.save(update_fields=["starts_at"])
            for name, price, stock in [
                ("Стандарт", "1000.00", 50),
                ("Комфорт", "1800.00", 30),
                ("VIP", "3000.00", 10),
            ]:
                SeatCategory.objects.get_or_create(
                    event=event,
                    name=name,
                    defaults={
                        "price": Decimal(price),
                        "old_price": Decimal(price) + 300 if name == "Стандарт" else None,
                        "stock": stock,
                    },
                )

            if not event.image:
                self.create_poster(event, i)

        self.create_promos(now, options["refresh_dates"])
        self.create_users()

        self.stdout.write(
            self.style.SUCCESS(
                "Демонстрационные данные созданы."
            )
        )

    def create_poster(self, event, number):
        colors = [
            "#172554",
            "#6b21a8",
            "#115e59",
            "#9a3412",
        ]

        image = Image.new(
            "RGB", (800, 500), colors[number % 4]
        )
        draw = ImageDraw.Draw(image)

        draw.ellipse(
            (420, 30, 770, 380),
            outline="white",
            width=8,
        )
        draw.rectangle(
            (50, 50, 350, 450),
            outline="white",
            width=5,
        )
        draw.text(
            (100, 200),
            f"EVENT {number + 1:02d}",
            fill="white",
            font_size=40,
        )

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        event.image.save(
            f"{event.slug}.png",
            ContentFile(buffer.getvalue()),
            save=True,
        )

    def create_promos(self, now, refresh_dates=False):
        for code, kind, value, minimum, limit in [
            ("STUDENT10", "percent", "10", "2000", 100),
            ("WELCOME10", "percent", "10", "1000", 100),
            ("SALE500", "fixed", "500", "1500", 20),
            ("BIGSALE", "fixed", "5000", "0", 10),
            ("LASTONE", "percent", "20", "0", 1),
            ("EXPIRED", "percent", "15", "0", 100),
        ]:
            promo, _ = PromoCode.objects.get_or_create(
                code=code,
                defaults={
                    "discount_type": kind,
                    "value": Decimal(value),
                    "min_order_amount": Decimal(minimum),
                    "usage_limit": limit,
                    "valid_from": now - timedelta(days=10),
                    "valid_to": (
                        now - timedelta(days=1)
                        if code == "EXPIRED"
                        else now + timedelta(days=30)
                    ),
                    "is_active": True,
                },
            )

            if refresh_dates and code != "EXPIRED" and promo.valid_to <= now:
                promo.valid_from = now - timedelta(days=1)
                promo.valid_to = now + timedelta(days=30)
                promo.save(update_fields=["valid_from", "valid_to"])

    def create_users(self):
        User = get_user_model()

        buyer, created = User.objects.get_or_create(
            username="buyer",
            defaults={
                "email": "buyer@example.com",
                "first_name": "Иван",
            },
        )

        if created:
            buyer.set_password("BuyerDemo2026!")
            buyer.save()

        manager, created = User.objects.get_or_create(
            username="manager",
            defaults={
                "email": "manager@example.com",
                "is_staff": True,
            },
        )

        if created:
            manager.set_password("ManagerDemo2026!")
            manager.save()

        group, _ = Group.objects.get_or_create(
            name="Менеджеры"
        )

        permissions = []

        for app, model_names in [
            ("catalog", [
                "category", "venue", "event", "seatcategory"
            ]),
            ("promotions", ["promocode"]),
        ]:
            for model_name in model_names:
                permissions.extend(
                    Permission.objects.filter(
                        content_type__app_label=app,
                        codename__in=[
                            f"view_{model_name}",
                            f"add_{model_name}",
                            f"change_{model_name}",
                        ],
                    )
                )

        permissions.extend(
            Permission.objects.filter(
                content_type__app_label="orders",
                codename__in=[
                    "view_order",
                    "change_order",
                    "view_orderitem",
                ],
            )
        )

        group.permissions.set(permissions)

        manager.is_staff = True
        manager.is_superuser = False
        manager.save()
        manager.groups.add(group)