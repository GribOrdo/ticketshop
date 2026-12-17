from datetime import date
from django.db.models import Min, Sum, Value, IntegerField
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework import mixins, permissions, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from accounts.permissions import IsManager
from .models import Category, Venue, Event, SeatCategory
from .serializers import CategorySerializer, VenueSerializer, EventSerializer, TicketSerializer

class EventPagination(PageNumberPagination):
    page_size = 8

def event_queryset():
    return Event.objects.select_related("category", "venue").prefetch_related("seat_categories").annotate(
        min_price=Min("seat_categories__price"), available_count=Coalesce(Sum("seat_categories__stock"), Value(0), output_field=IntegerField())
    )

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

class VenueViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Venue.objects.order_by("name")
    serializer_class = VenueSerializer
    permission_classes = [permissions.AllowAny]

class EventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = EventPagination

    @action(detail=False, methods=["get"])
    def stats(self, request):
        qs = self.get_queryset()
        return Response({"total": qs.count(), "in_stock": qs.filter(available_count__gt=0).count()})

    def get_queryset(self):
        qs = event_queryset().filter(is_active=True, starts_at__gt=timezone.now())
        if self.action != "list":
            return qs
        p = self.request.query_params
        search = p.get("search", "").strip().lower()
        if search:
            qs = qs.filter(search_index__contains=search)
        for key in ("category", "venue"):
            if p.get(key):
                try:
                    value = int(p[key])
                    if value < 1:
                        raise ValueError
                except ValueError:
                    raise ValidationError({key: "Укажите корректный идентификатор."})
                qs = qs.filter(**{key + "_id": value})
        if p.get("date"):
            try:
                day = date.fromisoformat(p["date"])
            except ValueError:
                raise ValidationError({"date": "Укажите дату в формате YYYY-MM-DD."})
            qs = qs.filter(starts_at__date=day)
        if p.get("stock") == "1":
            qs = qs.filter(available_count__gt=0)
        mapping = {"date": ("starts_at", "id"), "price": ("min_price", "id"),
                   "-price": ("-min_price", "id"), "title": ("name", "id")}
        return qs.order_by(*mapping.get(p.get("sort"), mapping["date"]))

class WriteCatalogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                          mixins.CreateModelMixin, mixins.UpdateModelMixin,
                          viewsets.GenericViewSet):
    permission_classes = [IsManager]

class ManagerEventViewSet(WriteCatalogViewSet):
    queryset = event_queryset()
    serializer_class = EventSerializer

class ManagerTicketViewSet(WriteCatalogViewSet):
    queryset = SeatCategory.objects.select_related("event")
    serializer_class = TicketSerializer
