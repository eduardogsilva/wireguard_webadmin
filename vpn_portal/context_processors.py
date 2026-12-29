from user_manager.models import UserAcl
from vpn_portal.functions import allowed_profiles
from vpn_portal.models import VpnDevice


def pending_device_requests(request):
    """Device requests waiting for approval, shown in the menu to the users who can decide them."""
    if not hasattr(request, 'user') or not request.user.is_authenticated:
        return {}
    pending_devices = VpnDevice.objects.filter(status='pending')
    if not pending_devices.exists():
        return {}
    user_acl = UserAcl.objects.filter(user=request.user, user_level__gte=30).first()
    if not user_acl:
        return {}
    return {'pending_vpn_devices': pending_devices.filter(profile__in=allowed_profiles(user_acl)).count()}
