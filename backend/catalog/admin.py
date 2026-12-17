from django.contrib import admin

from .models import Category, Venue, Event, SeatCategory


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    search_fields = ("name", "address")


class SeatCategoryInline(admin.TabularInline):
    model = SeatCategory
    extra = 1


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "name", "category", "venue",
        "starts_at", "is_active",
    )
    list_filter = (
        "category", "venue",
        "starts_at", "is_active",
    )
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SeatCategoryInline]


@admin.register(SeatCategory)
class SeatCategoryAdmin(admin.ModelAdmin):
    list_display = ("event", "name", "price", "stock")
    list_filter = ("name", "event__venue")
    search_fields = ("event__name", "name")
