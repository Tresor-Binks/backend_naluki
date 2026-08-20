from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/v1/auth/", include("accounts.urls")),
    path("api/v1/", include("places.urls")),
    path("api/v1/favorites/", include("favorites.urls")),
    path("api/v1/bookings/", include("bookings.urls")),
    path("api/v1/", include("reviews.urls")),
    path("api/v1/events/", include("events.urls")),
    path("api/v1/itineraries/", include("itineraries.urls")),
    path("api/v1/pro/", include("pro.urls")),
    path("api/v1/admin/", include("moderation.urls")),

    # Documentation OpenAPI / Swagger
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

if settings.DEBUG and settings.STORAGE_BACKEND == "local":
    # Sert les fichiers de MEDIA_ROOT en local/dev uniquement. En production,
    # les fichiers sont servis directement par le bucket cloud / CDN.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
