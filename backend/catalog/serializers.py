from uuid import uuid4
from rest_framework import serializers
from .models import Category, Venue, Event, SeatCategory

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]

class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = ["id", "name", "address"]

class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeatCategory
        fields = ["id", "event", "name", "price", "old_price", "stock"]

    def validate(self, attrs):
        obj = self.instance
        price = attrs.get("price", obj.price if obj else None)
        old = attrs.get("old_price", obj.old_price if obj else None)
        if old is not None and price is not None and old <= price:
            raise serializers.ValidationError({"old_price": "Старая цена должна быть выше текущей."})
        if obj and "event" in attrs and attrs["event"] != obj.event:
            raise serializers.ValidationError({"event": "Нельзя переносить категорию на другое мероприятие."})
        return attrs

class EventSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="name", max_length=200)
    category_name = serializers.CharField(source="category.name", read_only=True)
    venue_name = serializers.CharField(source="venue.name", read_only=True)
    venue_address = serializers.CharField(source="venue.address", read_only=True)
    tickets = TicketSerializer(source="seat_categories", many=True, read_only=True)
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True, allow_null=True)
    available = serializers.IntegerField(source="available_count", read_only=True)

    class Meta:
        model = Event
        fields = ["id", "title", "description", "category", "category_name", "venue",
                  "venue_name", "venue_address", "starts_at", "image", "is_active",
                  "tickets", "min_price", "available"]

    def create(self, validated_data):
        return Event.objects.create(slug="event-" + uuid4().hex, **validated_data)
