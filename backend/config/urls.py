from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from catalog.api import (EventViewSet, CategoryViewSet, VenueViewSet,
    ManagerEventViewSet, ManagerTicketViewSet)
from orders.api import OrderViewSet, ManagerOrderViewSet
from promotions.api import PromoCheck, ManagerPromoViewSet

router = DefaultRouter()
router.register("catalog/events", EventViewSet, basename="event")
router.register("catalog/categories", CategoryViewSet, basename="category")
router.register("catalog/venues", VenueViewSet, basename="venue")
router.register("orders", OrderViewSet, basename="order")
router.register("manager/events", ManagerEventViewSet, basename="manager-event")
router.register("manager/tickets", ManagerTicketViewSet, basename="manager-ticket")
router.register("manager/orders", ManagerOrderViewSet, basename="manager-order")
router.register("manager/promos", ManagerPromoViewSet, basename="manager-promo")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.api")),
    path("api/promo/check/", PromoCheck.as_view()),
    path("api/", include(router.urls)),
    path("accounts/", include("accounts.urls")),
    path("cart/", include("cart.urls")),
    path("orders/", include("orders.urls")),
    path("promotions/", include("promotions.urls")),
    path("", include("catalog.urls")),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
