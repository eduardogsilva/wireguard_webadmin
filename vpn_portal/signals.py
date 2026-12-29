from django.db.models.signals import pre_delete
from django.dispatch import receiver
from django.utils import timezone

from vpn_portal.models import VpnDevice, VpnSession


@receiver(pre_delete, sender=VpnDevice)
def end_sessions_of_deleted_device(sender, instance, **kwargs):
    """Devices are also deleted together with their peer, in the peer pages and in the API."""
    VpnSession.objects.filter(device=instance, ended_at__isnull=True).update(
        ended_at=timezone.now(), end_reason='device_removed'
    )
