from django.contrib import admin, messages
from django.utils import timezone

from .models import Order, OrderItem
from .services import OrderError, cancel_order


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

    readonly_fields = (
        "product", "price", "quantity"
    )

    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "__str__",
        "user",
        "status",
        "promo_code",
        "discount",
        "total_price",
        "created_at",
    )

    list_filter = ("status", "created_at")

    search_fields = (
        "full_name",
        "phone",
        "user__username",
        "promo_code",
    )

    readonly_fields = (
        "user",
        "status",
        "full_name",
        "phone",
        "comment",
        "promo",
        "promo_code",
        "discount",
        "created_at",
        "updated_at",
    )

    inlines = [OrderItemInline]

    actions = [
        "mark_confirmed",
        "mark_done",
        "cancel",
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        return (
            super().get_queryset(request)
            .select_related("user")
            .prefetch_related("items")
        )

    @admin.display(description="Итого, ₽")
    def total_price(self, order):
        return order.total_price

    @admin.action(
        description="Подтвердить заказы",
        permissions=["change"],
    )
    def mark_confirmed(self, request, queryset):
        count = queryset.filter(
            status=Order.Status.NEW
        ).update(
            status=Order.Status.CONFIRMED,
            updated_at=timezone.now(),
        )

        self.message_user(
            request, f"Подтверждено заказов: {count}"
        )

    @admin.action(
        description="Завершить заказы",
        permissions=["change"],
    )
    def mark_done(self, request, queryset):
        count = queryset.filter(
            status=Order.Status.CONFIRMED
        ).update(
            status=Order.Status.DONE,
            updated_at=timezone.now(),
        )

        self.message_user(
            request, f"Завершено заказов: {count}"
        )

    @admin.action(
        description="Отменить и вернуть места",
        permissions=["change"],
    )
    def cancel(self, request, queryset):
        count = 0

        for order in queryset:
            try:
                cancel_order(order, manager=True)
                count += 1
            except OrderError as error:
                self.message_user(
                    request,
                    str(error),
                    level=messages.WARNING,
                )

        self.message_user(
            request, f"Отменено заказов: {count}"
        )
