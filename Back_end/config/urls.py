"""Bảng định tuyến gốc: mọi API nằm dưới /api/ (khớp API_CONFIG.BASE_URL của frontend)."""
from django.urls import include, path

from apps.core.views import health

urlpatterns = [
    path("api/health", health),
    path("api/", include("apps.core.urls")),
    path("api/", include("apps.museums.urls")),
    path("api/", include("apps.tickets.urls")),
    path("api/", include("apps.events.urls")),
    path("api/", include("apps.groups.urls")),
    path("api/", include("apps.surveys.urls")),
    path("api/", include("apps.customers.urls")),
    path("api/", include("apps.support.urls")),
    path("api/", include("apps.staff.urls")),
    path("api/", include("apps.core.manager_catalog_urls")),
    path("api/", include("apps.events.manager_urls")),
    path("api/", include("apps.management.urls")),
]
