import ipaddress
import random
import re
import smtplib
import subprocess
from datetime import timedelta
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid
from itertools import chain

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Count, Min, Q
from django.http import Http404
from django.utils import timezone

from user_manager.models import UserAcl
from vpn_invite.models import InviteSettings, PeerInvite
from wireguard.models import Peer, WireGuardInstance
from wireguard_tools.models import EmailSettings

SMTP_TIMEOUT_SECONDS = 15


def user_has_access_to_instance(user_acl: UserAcl, instance: WireGuardInstance):
    if user_acl.peer_groups.all():
        if user_acl.peer_groups.filter(server_instance=instance).exists():
            return True
    else:
        return True
    return False


def user_has_access_to_peer(user_acl: UserAcl, peer: Peer):
    if user_acl.peer_groups.all():
        if user_acl.peer_groups.filter(peer=peer).exists():
            return True
        if user_acl.peer_groups.filter(server_instance=peer.wireguard_instance).exists():
            return True
    else:
        return True
    return False


def user_allowed_instances(user_acl: UserAcl):
    if not user_acl.peer_groups.exists():
        return WireGuardInstance.objects.all().order_by('instance_id')
    instances_from_groups = WireGuardInstance.objects.filter(peergroup__in=user_acl.peer_groups.all())    
    instances_from_peers = WireGuardInstance.objects.filter(peer__peergroup__in=user_acl.peer_groups.all())
    return instances_from_groups.union(instances_from_peers).order_by('instance_id')


def user_allowed_peers(user_acl: UserAcl, instance: WireGuardInstance):
    base_qs = Peer.objects.filter(wireguard_instance=instance)

    if not user_acl.peer_groups.exists():
        return base_qs.order_by('sort_order')

    return (
        base_qs.filter(
            Q(peergroup__in=user_acl.peer_groups.all()) |
            Q(wireguard_instance__peergroup__in=user_acl.peer_groups.filter(server_instance=instance))
        ).distinct().order_by('sort_order')
    )


def is_valid_ip_or_hostname(value):
    """Check if a given string is a valid IP address or hostname."""
    try:
        ipaddress.ip_address(value)
        return True
    except:
        pass
    
    # Regex to check valid hostname (RFC 1123)
    hostname_regex = r'^((?!-)[A-Za-z0-9-]{1,63}(?<!-)\.)+[A-Za-z]{2,18}$' 
    if re.match(hostname_regex, value):
        return True
    
    return False


def list_network_interfaces():
    cmd = "ip link show | grep UP"
    try:
        cmd_output = subprocess.check_output(cmd, shell=True, text=True)
    except:
        cmd_output = ''

    interfaces = []
    for line in cmd_output.split('\n'):
        if line:
            parts = line.split(': ')
            if len(parts) > 1:
                interface_name = parts[1].split('@')[0]
                interfaces.append(interface_name)

    return interfaces


def default_sort_peers(wireguard_instance: WireGuardInstance):
    peers = Peer.objects.filter(wireguard_instance=wireguard_instance)
    orders = peers.aggregate(
        total=Count('sort_order'), unique=Count('sort_order', distinct=True), first=Min('sort_order'),
    )
    if not orders['total'] or (orders['first'] > 0 and orders['unique'] == orders['total']):
        return

    last_order = 0
    changed = []
    ordered = peers.filter(sort_order__gt=0).only('sort_order').order_by('sort_order', 'created', 'uuid')
    pending = peers.filter(sort_order__lte=0).only('sort_order').order_by('created', 'uuid')
    for peer in chain(ordered, pending):
        if peer.sort_order <= last_order:
            peer.sort_order = last_order + 1
            changed.append(peer)
        last_order = peer.sort_order
    Peer.objects.bulk_update(changed, ['sort_order'])


def move_relative(queryset, source_uuid, target_uuid, position):
    orders = dict(queryset.filter(uuid__in=[source_uuid, target_uuid]).values_list('uuid', 'sort_order'))
    if len(orders) != 2:
        raise Http404

    first, last = sorted(orders.values())
    items = list(queryset.filter(sort_order__range=(first, last)).only('sort_order').order_by('sort_order'))
    sort_orders = [item.sort_order for item in items]
    if orders[source_uuid] < orders[target_uuid]:
        source = items.pop(0)
        items.insert(len(items) if position == 'after' else len(items) - 1, source)
    else:
        source = items.pop()
        items.insert(0 if position == 'before' else 1, source)

    changed = []
    for item, sort_order in zip(items, sort_orders):
        if item.sort_order != sort_order:
            item.sort_order = sort_order
            changed.append(item)
    queryset.model.objects.bulk_update(changed, ['sort_order'])


def create_random_password(length, complexity):
    if complexity == 'digits':
        characters = '0123456789'
    elif complexity == 'letters':
        characters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    elif complexity == 'letters_digits':
        characters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    else:
        characters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()'
    return ''.join(random.choice(characters) for _ in range(length))



def replace_message_variables(message: str, peer_invite: PeerInvite, invite_settings: InviteSettings):
    # The & at the end is to prevent the token from being concatenated with any other template text.
    message = message.replace('{invite_url}', f'{invite_settings.invite_url}?token={peer_invite.uuid}&')
    message = message.replace('{expire_minutes}', f'{invite_settings.invite_expiration}')
    return message


def get_peer_invite_data(peer_invite: PeerInvite, invite_settings: InviteSettings):
    data = {
        # The & at the end is to prevent the token from being concatenated with any other template text.
        'url': f'{invite_settings.invite_url}?token={peer_invite.uuid}&',
        'password': peer_invite.invite_password,
        'expiration': peer_invite.invite_expiration.isoformat(),
        'email_subject': replace_message_variables(invite_settings.invite_email_subject, peer_invite, invite_settings),
        'email_body': replace_message_variables(invite_settings.invite_email_body, peer_invite, invite_settings),
        'whatsapp_body': replace_message_variables(invite_settings.invite_whatsapp_body, peer_invite, invite_settings),
        'text_body': replace_message_variables(invite_settings.invite_text_body, peer_invite, invite_settings),
        'uuid': str(peer_invite.uuid),
    }
    return data


def create_peer_invite(peer: Peer, invite_settings: InviteSettings):
    if invite_settings.enforce_random_password or not invite_settings.default_password:
        password = create_random_password(invite_settings.random_password_length, invite_settings.random_password_complexity)
    else:
        password = invite_settings.default_password

    peer_invite = PeerInvite.objects.create(
        peer=peer, invite_password=password[:32], invite_expiration=timezone.now() + timedelta(minutes=invite_settings.invite_expiration)
    )
    return peer_invite


def send_email(destination, subject, body):
    success = 'error'
    message = ''
    try:
        validate_email(destination)
    except ValidationError:
        return 'error', 'Invalid email address.'

    email_settings = EmailSettings.objects.filter(name='email_settings', enabled=True).first()
    if not email_settings:
        message = 'Email not configured.'
        return success, message

    try:
        msg = MIMEText(body, 'plain')
        msg['Subject'] = subject
        msg['From'] = email_settings.smtp_from_address
        msg['To'] = destination
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = make_msgid(domain=email_settings.smtp_from_address.split('@')[-1])

        if email_settings.smtp_encryption.lower() == 'ssl':
            server = smtplib.SMTP_SSL(email_settings.smtp_host, email_settings.smtp_port, timeout=SMTP_TIMEOUT_SECONDS)
        elif email_settings.smtp_encryption.lower() in ['none', 'noauth']:
            server = smtplib.SMTP(email_settings.smtp_host, email_settings.smtp_port, timeout=SMTP_TIMEOUT_SECONDS)
        else:
            server = smtplib.SMTP(email_settings.smtp_host, email_settings.smtp_port, timeout=SMTP_TIMEOUT_SECONDS)
            server.starttls()

        if email_settings.smtp_username and email_settings.smtp_password and email_settings.smtp_encryption.lower() != 'noauth':
            server.login(email_settings.smtp_username, email_settings.smtp_password)

        server.sendmail(email_settings.smtp_from_address, destination, msg.as_string())
        server.quit()
        success = 'success'
        message = 'Email sent successfully.'
    except Exception as e:
        success = 'error'
        message = f'Error sending email: {str(e)}'

    return success, message
