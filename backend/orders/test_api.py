from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APITestCase
from accounts.models import User
from catalog.models import Category, Venue, Event, SeatCategory
from orders.models import Order
from promotions.models import PromoCode

class PlatformTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        now = timezone.now()
        category = Category.objects.create(name="Концерты", slug="concerts")
        venue = Venue.objects.create(name="Площадка", address="Адрес")
        cls.event = Event.objects.create(name="КОНЦЕРТ", slug="test-concert", category=category, venue=venue, starts_at=now+timedelta(days=1))
        cls.past = Event.objects.create(name="Прошедшее", slug="past-event", category=category, venue=venue, starts_at=now-timedelta(days=1))
        cls.a = SeatCategory.objects.create(event=cls.event, name="Стандарт", price=1000, stock=10)
        cls.b = SeatCategory.objects.create(event=cls.event, name="VIP", price=2000, stock=10)
        cls.old = SeatCategory.objects.create(event=cls.past, name="Стандарт", price=100, stock=10)
        cls.buyer = User.objects.create_user("testbuyer", password="TestBuyer!241520")
        cls.other = User.objects.create_user("other")
        cls.manager = User.objects.create_user("testmanager")
        cls.manager.groups.add(Group.objects.create(name="Менеджеры"))
        cls.promo = PromoCode.objects.create(code="STUDENT10", discount_type="percent", value=10,
            min_order_amount=2000, usage_limit=1, valid_from=now-timedelta(days=1), valid_to=now+timedelta(days=1))

    def submit(self, items=None, promo="", **extra):
        return self.client.post("/api/orders/", {"full_name":"Григорий Белов", "phone":"+79000000000",
            "items": items if items is not None else [{"ticket_id": self.a.pk,"quantity":2}],
            "promo_code":promo, **extra}, format="json")

    def login(self, user=None):
        self.client.force_authenticate(user or self.buyer)

    def test_public_catalog(self):
        r = self.client.get("/api/catalog/events/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["count"], 1)

    def test_case_insensitive_cyrillic(self):
        self.assertEqual(self.client.get("/api/catalog/events/?search=концерт").data["count"], 1)

    def test_past_hidden(self):
        self.assertEqual(self.client.get(f"/api/catalog/events/{self.past.pk}/").status_code, 404)

    def test_anonymous_me_denied(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_login_jwt(self):
        r = self.client.post("/api/auth/token/", {"username":"testbuyer", "password":"TestBuyer!241520"})
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer "+r.data["access"])
        self.assertEqual(self.client.get("/api/auth/me/").data["role"], "customer")

    def test_registration_role_cannot_be_forged(self):
        r = self.client.post("/api/auth/register/", {"username":"newbuyer","email":"a@example.test",
                            "password":"Unique!241520Strong", "is_superuser":True}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertFalse(User.objects.get(username="newbuyer").is_superuser)

