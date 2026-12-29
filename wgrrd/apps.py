from django.apps import AppConfig


class WgrrdConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'wgrrd'

    def ready(self):
        from wgrrd import signals  # noqa: F401
