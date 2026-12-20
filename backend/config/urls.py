"""Root URL configuration for CompSciTrail.

Note: Per Section 20 specification, no setup or health endpoints are exposed here.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # Django Web UI (MVT Templates)
    path("", include("apps.public_site.web_urls")),
    path("accounts/", include("apps.accounts.web_urls")),
    path("curriculum/", include("apps.curriculum.web_urls")),
    path("web-admin/", include("apps.web_admin.web_urls")),
    # Django Admin
    path("admin/", admin.site.urls),
    # REST API (DRF + JWT)
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/accounts/", include("apps.accounts.urls")),
    path("api/public/", include("apps.public_site.urls")),
    path("api/curriculum/", include("apps.curriculum.urls")),
    path("api/web-admin/", include("apps.web_admin.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
