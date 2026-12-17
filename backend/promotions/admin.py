from django.contrib import admin

from .models import PromoCode


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "discount_type",
        "value",
        "min_order_amount",
        "used_count",
        "usage_limit",
        "valid_to",
        "is_active",
    )

    list_filter = (
        "discount_type",
        "is_active",
        "valid_to",
    )

    search_fields = ("code",)
    readonly_fields = ("used_count",)