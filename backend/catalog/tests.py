from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, Venue, Event, SeatCategory


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name="Концерты", slug="concerts"
        )
        cls.venue = Venue.objects.create(
            name="Концертный зал",
            address="ул. Ленина, 10",
        )
        cls.event = Event.objects.create(
            category=cls.category,
            venue=cls.venue,
            name="Вечер джаза",
            slug="jazz",
            starts_at=timezone.now() + timedelta(days=3),
        )
        cls.past_event = Event.objects.create(
            category=cls.category,
            venue=cls.venue,
            name="Прошедший концерт",
            slug="past",
            starts_at=timezone.now() - timedelta(days=1),
        )
        cls.seat = SeatCategory.objects.create(
            event=cls.event,
            name="Стандарт",
            price=1000,
            stock=10,
        )

    def test_past_event_is_hidden(self):
        response = self.client.get(
            reverse("catalog:product_list")
        )
        self.assertContains(response, self.event.name)
        self.assertNotContains(
            response, self.past_event.name
        )

    def test_past_event_detail_is_unavailable(self):
        response = self.client.get(
            self.past_event.get_absolute_url()
        )
        self.assertEqual(response.status_code, 404)

    def test_search_ignores_case(self):
        response = self.client.get(
            reverse("catalog:product_list"),
            {"q": "ДЖАЗА"},
        )
        self.assertContains(response, "Вечер джаза")

    def test_venue_filter(self):
        other = Venue.objects.create(
            name="Другая площадка",
            address="Другой адрес",
        )

        response = self.client.get(
            reverse("catalog:product_list"),
            {"venue": other.pk},
        )
        self.assertNotContains(response, self.event.name)

    def test_date_filter(self):
        event_date = timezone.localtime(
            self.event.starts_at
        ).date()

        response = self.client.get(
            reverse("catalog:product_list"),
            {"date": event_date.isoformat()},
        )
        self.assertContains(response, self.event.name)

    def test_event_page_shows_seat_category(self):
        response = self.client.get(
            self.event.get_absolute_url()
        )
        self.assertContains(response, "Стандарт")
        self.assertContains(response, "Свободных мест: 10")

    def test_pagination(self):
        for i in range(10):
            Event.objects.create(
                category=self.category,
                venue=self.venue,
                name=f"Концерт {i}",
                slug=f"concert-{i}",
                starts_at=timezone.now() + timedelta(days=5),
            )

        response = self.client.get(
            reverse("catalog:product_list"),
            {"page": 2},
        )

        self.assertEqual(response.context["page"].number, 2)
        self.assertEqual(
            len(response.context["page"].object_list), 3
        )
