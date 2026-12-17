from rest_framework import serializers
from .models import Order, OrderItem
from .services import TRANSITIONS

class ItemInput(serializers.Serializer):
    ticket_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=6)

class OrderInput(serializers.Serializer):
    full_name = serializers.CharField(max_length=150, min_length=2)
    phone = serializers.CharField(max_length=30)
    comment = serializers.CharField(allow_blank=True, required=False, default="")

    def validate_phone(self, value):
        if len([c for c in value if c.isdigit()]) != 11:
            raise serializers.ValidationError("Укажите телефон из 11 цифр.")
        return value
    promo_code = serializers.CharField(max_length=50, allow_blank=True, required=False, default="")
    items = ItemInput(many=True, allow_empty=False, max_length=100)

class ItemSerializer(serializers.ModelSerializer):
    ticket_id = serializers.IntegerField(source="product_id", read_only=True)
    event_title = serializers.CharField(source="product.event.name", read_only=True)
    category_name = serializers.CharField(source="product.name", read_only=True)
    class Meta:
        model = OrderItem
        fields = ["id", "ticket_id", "event_title", "category_name", "price", "quantity"]

class OrderSerializer(serializers.ModelSerializer):
    items = ItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    total = serializers.DecimalField(source="total_price", max_digits=12, decimal_places=2, read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    allowed_transitions = serializers.SerializerMethodField()
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Order
        fields = ["id", "username", "full_name", "phone", "comment", "status", "status_display",
                  "promo_code", "subtotal", "discount", "total", "created_at",
                  "items", "allowed_transitions"]

    def get_allowed_transitions(self, obj):
        return TRANSITIONS.get(obj.status, [])

class StatusInput(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)
