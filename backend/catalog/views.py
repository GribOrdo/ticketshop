from django.shortcuts import render

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .forms import EventFilterForm
from .models import Category, Event


SORT_OPTIONS = {
    "date": "starts_at",
    "name": "name",
    "new": "-created_at",
}


def product_list(request, category_slug=None):
    events = Event.objects.filter(
        is_active=True,
        starts_at__gt=timezone.now(),
    ).select_related(
        "category", "venue"
    ).prefetch_related("seat_categories")

    category = None

    if category_slug:
        category = get_object_or_404(
            Category, slug=category_slug
        )
        events = events.filter(category=category)

    form = EventFilterForm(request.GET)
    sort = "date"

    if form.is_valid():
        data = form.cleaned_data

        if data["q"]:
            events = events.filter(
                search_index__contains=data["q"].lower()
            )

        if data["category"]:
            events = events.filter(
                category=data["category"]
            )

        if data["venue"]:
            events = events.filter(venue=data["venue"])

        if data["date"]:
            events = events.filter(
                starts_at__date=data["date"]
            )

        sort = data["sort"] or "date"

    else:
        events = events.none()

    events = events.order_by(SORT_OPTIONS[sort], "pk")

    paginator = Paginator(events, 8)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "catalog/product_list.html",
        {
            "page": page,
            "form": form,
            "category": category,
        },
    )


def product_detail(request, slug):
    event = get_object_or_404(
        Event.objects.select_related(
            "category", "venue"
        ).prefetch_related("seat_categories"),
        slug=slug,
        is_active=True,
        starts_at__gt=timezone.now(),
    )

    return render(
        request,
        "catalog/product_detail.html",
        {"event": event},
    )
