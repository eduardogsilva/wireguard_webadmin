from django.apps import AppConfig


class VpnPortalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'vpn_portal'

    def ready(self):
        from vpn_portal import signals  # noqa: F401
