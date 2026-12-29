from functools import partial

from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from wgrrd.functions import delete_peer_rrd
from wireguard.models import Peer


@receiver(post_delete, sender=Peer)
def delete_traffic_history(sender, instance, **kwargs):
    """Runs for every deletion, including the peers deleted together with their instance or VPN Portal device."""
    transaction.on_commit(partial(delete_peer_rrd, instance.uuid))
