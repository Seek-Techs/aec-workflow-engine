from django.apps import AppConfig


class HistoryConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.history"

    def ready(self):
        # Register the C.5 identity models with Django's app registry.
        from . import identity  # noqa: F401
