"""top-level url config for the moodify project."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # django's built-in login/logout/password views (templates in registration/)
    path("accounts/", include("django.contrib.auth.urls")),
    # everything else is handled by the music app
    path("", include("music.urls")),
]

# while developing, let django serve the uploaded avatar images
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
