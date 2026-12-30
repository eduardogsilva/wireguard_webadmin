from django.http import Http404
from django.shortcuts import render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from accounts.challenge import challenge_is_solved
from vpn_invite.models import PeerInvite, InviteSettings
from wireguard_tools.functions import get_config_servers, sign_invite_access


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
        if not challenge_is_solved(request, 'invite'):
            context['error'] = _('We could not verify your browser. Try again.')
        elif password and password == peer_invite.invite_password:
            context['authenticated'] = True
            context['password'] = password
            context['access'] = sign_invite_access(peer_invite)
            context['servers'] = get_config_servers(peer_invite.peer.wireguard_instance)
            context['qr_disabled'] = not peer_invite.peer.private_key
            context['downloads'] = invite_settings.download_links
        else:
            context['error'] = _('Invalid password. Please try again.')

    return render(request, 'vpn_invite/public_vpn_invite.html', context=context)
