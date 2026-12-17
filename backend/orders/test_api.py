from datetime import timedelta
from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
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

    def test_anonymous_order_denied(self):
        self.assertEqual(self.submit().status_code, 401)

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

    def test_customer_manager_forbidden(self):
        self.login()
        self.assertEqual(self.client.get("/api/manager/orders/").status_code, 403)

    def test_manager_allowed(self):
        self.login(self.manager)
        self.assertEqual(self.client.get("/api/manager/orders/").status_code, 200)

    def test_order_price_and_stock(self):
        self.login()
        r = self.submit(status="done", total=1, items=[{"ticket_id":self.a.pk, "quantity":2, "price":1}])
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["total"], 2000)
        self.assertEqual(r.data["status"], "new")
        self.a.refresh_from_db()
        self.assertEqual(self.a.stock, 8)

    def test_past_order_rejected(self):
        self.login()
        self.assertEqual(self.submit([{"ticket_id":self.old.pk,"quantity":1}]).status_code,400)
        self.assertEqual(Order.objects.count(),0)

    def test_six_across_categories(self):
        self.login()
        r = self.submit([{"ticket_id":self.a.pk,"quantity":4},{"ticket_id":self.b.pk,"quantity":3}])
        self.assertEqual(r.status_code,400)
        self.assertEqual(Order.objects.count(),0)

    def test_insufficient_stock_rolls_back(self):
        SeatCategory.objects.filter(pk=self.b.pk).update(stock=0)
        self.login()
        r = self.submit([{"ticket_id":self.a.pk,"quantity":1},{"ticket_id":self.b.pk,"quantity":1}],promo="STUDENT10")
        self.assertEqual(r.status_code,400)
        self.a.refresh_from_db(); self.promo.refresh_from_db()
        self.assertEqual(self.a.stock,10)
        self.assertEqual(self.promo.used_count,0)
        self.assertFalse(Order.objects.exists())

    def test_foreign_detail_and_cancel(self):
        self.login()
        pk = self.submit().data["id"]
        self.login(self.other)
        self.assertEqual(self.client.get(f"/api/orders/{pk}/").status_code,404)
        self.assertEqual(self.client.post(f"/api/orders/{pk}/cancel/").status_code,404)

    def test_promo_preview_and_minimum(self):
        self.assertEqual(self.client.post("/api/promo/check/",{"code":"student10","subtotal":2000}).data["discount"],200)
        self.assertEqual(self.client.post("/api/promo/check/",{"code":"STUDENT10","subtotal":1000}).status_code,400)

    def test_promo_rechecked_and_counted(self):
        self.login()
        r = self.submit(promo="student10")
        self.assertEqual(r.status_code,201)
        self.assertEqual(r.data["total"],1800)
        self.assertEqual(self.submit(promo="STUDENT10").status_code,400)
        self.promo.refresh_from_db()
        self.assertEqual(self.promo.used_count,1)

    def test_expired_promo(self):
        now = timezone.now()
        PromoCode.objects.filter(pk=self.promo.pk).update(valid_from=now-timedelta(days=2),valid_to=now-timedelta(days=1))
        self.login()
        self.assertEqual(self.submit(promo="STUDENT10").status_code,400)
        self.assertFalse(Order.objects.exists())

    def test_invalid_status(self):
        self.login()
        pk = self.submit().data["id"]
        self.login(self.manager)
        self.assertEqual(self.client.post(f"/api/manager/orders/{pk}/status/",{"status":"done"}).status_code,400)
        self.assertEqual(Order.objects.get(pk=pk).status,"new")

    def test_cancel_restores_only_once(self):
        self.login()
        pk = self.submit().data["id"]
        url = f"/api/orders/{pk}/cancel/"
        self.assertEqual(self.client.post(url).status_code,200)
        self.assertEqual(self.client.post(url).status_code,400)
        self.a.refresh_from_db()
        self.assertEqual(self.a.stock,10)

    def test_manager_valid_transition(self):
        self.login()
        pk = self.submit().data["id"]
        self.login(self.manager)
        r = self.client.post(f"/api/manager/orders/{pk}/status/",{"status":"confirmed"})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.data["status"],"confirmed")

    def test_manager_promo_deactivation(self):
        self.login(self.manager)
        r = self.client.patch(f"/api/manager/promos/{self.promo.pk}/",{"is_active":False},format="json")
        self.assertEqual(r.status_code,200)
        self.login()
        self.assertEqual(self.submit(promo="STUDENT10").status_code,400)

    def test_pagination_category_venue_filter(self):
        for i in range(9):
            Event.objects.create(name=f"Концерт {i}", slug=f"concert-{i}",
                category=self.event.category, venue=self.event.venue,
                starts_at=timezone.now()+timedelta(days=2+i))
        query = {"category": self.event.category_id, "venue": self.event.venue_id, "sort":"date"}
        response = self.client.get("/api/catalog/events/", query)
        self.assertEqual(response.data["count"], 10)
        self.assertEqual(len(response.data["results"]), 8)
        query["page"] = 2
        self.assertEqual(len(self.client.get("/api/catalog/events/", query).data["results"]), 2)

    def test_fixed_discount_capped(self):
        self.promo.discount_type = "fixed"
        self.promo.value = 10000
        self.promo.min_order_amount = 0
        self.promo.save()
        self.login()
        response = self.submit(promo="STUDENT10")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["discount"], 2000)
        self.assertEqual(response.data["total"], 0)

    def test_manager_creates_event_multipart(self):
        self.login(self.manager)
        buffer = BytesIO()
        Image.new("RGB", (10, 10), "blue").save(buffer, format="PNG")
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            image = SimpleUploadedFile("poster.png", buffer.getvalue(), content_type="image/png")
            r = self.client.post("/api/manager/events/", {"title":"Новое мероприятие",
                "description":"Тест", "category":self.event.category_id, "venue":self.event.venue_id,
                "starts_at":(timezone.now()+timedelta(days=1)).isoformat(), "is_active":"true", "image":image},
                format="multipart")
            self.assertEqual(r.status_code,201)
            pk = r.data["id"]
            self.assertTrue(Event.objects.get(pk=pk).image.name)
            self.assertEqual(self.client.get(f"/api/catalog/events/{pk}/").status_code,200)
