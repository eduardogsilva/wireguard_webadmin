from django.http import Http404
from django.shortcuts import render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from vpn_invite.models import PeerInvite, InviteSettings
from wireguard_tools.functions import get_config_servers


@never_cache
def view_public_vpn_invite(request):
    PeerInvite.objects.filter(invite_expiration__lt=timezone.now()).delete()
    try:
        peer_invite = PeerInvite.objects.get(uuid=request.GET.get('token'))
        invite_settings = InviteSettings.objects.get(name='default_settings')
    except:
        raise Http404

    context = {
        'peer_invite': peer_invite,
        'invite_settings': invite_settings,
        'authenticated': False,
        'error': '',
    }

    if request.method == 'POST':
        password = request.POST.get('password', '')
        # Check if the provided password matches the invite password
        if password and password == peer_invite.invite_password:
            context['authenticated'] = True
            context['password'] = password
            context['servers'] = get_config_servers(peer_invite.peer.wireguard_instance)
            context['qr_disabled'] = not peer_invite.peer.private_key
            context['downloads'] = [
                (getattr(invite_settings, f'download_{i}_label'), getattr(invite_settings, f'download_{i}_url'))
                for i in range(1, 6)
                if getattr(invite_settings, f'download_{i}_enabled') and getattr(invite_settings, f'download_{i}_url')
            ]
        else:
            context['error'] = _('Invalid password. Please try again.')

    return render(request, 'vpn_invite/public_vpn_invite.html', context=context)
