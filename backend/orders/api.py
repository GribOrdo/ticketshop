from rest_framework import mixins, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from accounts.permissions import IsManager
from .models import Order
from .serializers import OrderInput, OrderSerializer, StatusInput
from .services import place_order, change_status, cancel_order, OrderError
from promotions.services import PromoError
from django.db import OperationalError

class OrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = OrderSerializer
    def get_queryset(self):
        return self.request.user.orders.select_related("user").prefetch_related("items__product__event")
    def create(self, request):
        serializer = OrderInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        items = data.pop("items")
        promo_code = data.pop("promo_code")
        ids = [row["ticket_id"] for row in items]
        if len(ids) != len(set(ids)):
            raise ValidationError({"items": "Категория мест не должна повторяться."})
        try:
            order = place_order(request.user, data,
                {str(row["ticket_id"]): row["quantity"] for row in items}, promo_code)
        except PromoError as error:
            raise ValidationError({"promo_code": str(error)})
        except OrderError as error:
            raise ValidationError({"items": str(error)})
        except OperationalError as error:
            if "locked" not in str(error).lower():
                raise
            raise ValidationError({"detail": "База занята, повторите попытку."})
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        try:
            cancel_order(order)
        except OrderError as error:
            raise ValidationError({"status": str(error)})
        return Response(OrderSerializer(order).data)

class ManagerOrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    permission_classes = [IsManager]
    serializer_class = OrderSerializer
    def get_queryset(self):
        qs = Order.objects.select_related("user").prefetch_related("items__product__event")
        value = self.request.query_params.get("status")
        if value:
            if value not in Order.Status.values:
                raise ValidationError({"status": "Неизвестный статус."})
            qs = qs.filter(status=value)
        return qs
    @action(detail=True, methods=["post"], url_path="status")
    def set_status(self, request, pk=None):
        serializer = StatusInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            order = change_status(self.get_object(), serializer.validated_data["status"])
        except OrderError as error:
            raise ValidationError({"status": str(error)})
        return Response(OrderSerializer(order).data)
