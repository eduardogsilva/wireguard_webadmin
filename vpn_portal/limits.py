import ipaddress
from datetime import timedelta

from django.utils import timezone

from vpn_portal.models import PortalAttempt

ATTEMPTS_PER_MINUTE = 10
FAILURES_PER_HOUR = 20
# Larger than the limit of the address: it only stops an attack that comes from many addresses
ACCOUNT_FAILURES_PER_HOUR = 50
EMAILS_PER_HOUR = 5


def get_client_ip(request):
    """Address of the visitor. Only a proxy in a private network can tell it, in the last address of the header."""
    peer = request.META.get('REMOTE_ADDR', '')
    forwarded_ip = request.headers.get('X-Forwarded-For', '').rpartition(',')[2].strip()
    try:
        if ipaddress.ip_address(peer).is_private and forwarded_ip:
            return str(ipaddress.ip_address(forwarded_ip))
    except ValueError:
        pass
    return peer


def _address_key(client_ip):
    """An IPv6 client usually owns a whole /64, so it counts as one address."""
    try:
        address = ipaddress.ip_address(client_ip)
    except ValueError:
        return client_ip
    if address.version == 6 and not address.ipv4_mapped:
        return str(ipaddress.ip_network(f'{address}/64', strict=False))
    return str(getattr(address, 'ipv4_mapped', None) or address)


def _reserve(kind, key, limit, period):
    """Count before checking the limit, so requests sent at the same time cannot pass together."""
    attempt = PortalAttempt.objects.create(kind=kind, key=key)
    if PortalAttempt.objects.filter(kind=kind, key=key, created__gt=timezone.now() - period).count() > limit:
        attempt.delete()
        return None
    return attempt


def allow_attempt(request):
    return bool(_reserve('attempt', _address_key(get_client_ip(request)), ATTEMPTS_PER_MINUTE, timedelta(minutes=1)))


def reserve_failure(request, account):
    """
    Count a password or code as wrong before it is checked. Returns the records to delete when it is right, or None
    when the address or the account reached the limit.
    """
    if not allow_attempt(request):
        return None
    failures = []
    for kind, key, limit in (
        ('failure', _address_key(get_client_ip(request)), FAILURES_PER_HOUR),
        ('account_failure', account, ACCOUNT_FAILURES_PER_HOUR),
    ):
        failure = _reserve(kind, key, limit, timedelta(hours=1))
        if not failure:
            clear_failures(failures)
            return None
        failures.append(failure)
    return failures


def clear_failures(failures):
    PortalAttempt.objects.filter(pk__in=[failure.pk for failure in failures]).delete()


def allow_email(email):
    return bool(_reserve('email', email, EMAILS_PER_HOUR, timedelta(hours=1)))


def clear_emails(email):
    PortalAttempt.objects.filter(kind='email', key=email).delete()


def delete_old_attempts():
    PortalAttempt.objects.filter(created__lt=timezone.now() - timedelta(hours=1)).delete()
