from decimal import Decimal
from rest_framework import serializers, permissions, views
from rest_framework.response import Response
from accounts.permissions import IsManager
from catalog.api import WriteCatalogViewSet
from .models import PromoCode
from .services import validate_promo, calculate_discount, PromoError

class PromoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = ["id", "code", "discount_type", "value", "valid_from", "valid_to",
                  "usage_limit", "used_count", "min_order_amount", "is_active"]
        read_only_fields = ["used_count"]

    def validate_code(self, value):
        value = value.strip().upper()
        qs = PromoCode.objects.filter(code=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Такой промокод уже существует.")
        return value

    def validate(self, attrs):
        def val(key, default=None):
            return attrs.get(key, getattr(self.instance, key, default))
        if val("discount_type") == "percent" and val("value") > 100:
            raise serializers.ValidationError({"value": "Процент не может превышать 100."})
        if val("valid_from") >= val("valid_to"):
            raise serializers.ValidationError({"valid_to": "Дата окончания должна быть позже начала."})
        limit = val("usage_limit")
        if limit is not None and limit < max(1, val("used_count", 0)):
            raise serializers.ValidationError({"usage_limit": "Лимит должен быть положительным и не меньше использований."})
        return attrs

class ManagerPromoViewSet(WriteCatalogViewSet):
    queryset = PromoCode.objects.all()
    serializer_class = PromoSerializer
    permission_classes = [IsManager]

class PromoInput(serializers.Serializer):
    code = serializers.CharField(max_length=50)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0"))

class PromoCheck(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PromoInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            promo = validate_promo(data["code"], data["subtotal"])
        except PromoError as error:
            raise serializers.ValidationError({"code": str(error)})
        discount = calculate_discount(promo, data["subtotal"])
        return Response({"code": promo.code, "discount": float(discount),
                         "total": float(data["subtotal"] - discount)})
