from django.apps import AppConfig


class MusicConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "music"

    def ready(self):
        # hook up our signal handlers (auto-create a profile for new users)
        from . import signals  # noqa: F401
