from django.urls import path

from .views_api import (
    api_v2_manage_cluster_manage_status,
    api_v2_manage_cluster_status,
    api_v2_manage_dns_record,
    api_v2_manage_peer,
    api_v2_peer_detail,
    api_v2_peer_invite,
    api_v2_peer_list,
    api_v2_peer_traffic,
    api_v2_wireguard_status,
)
from .views_gatekeeper import (
    api_v2_gatekeeper_domain,
    api_v2_gatekeeper_email,
    api_v2_gatekeeper_ip,
    api_v2_gatekeeper_options,
    api_v2_gatekeeper_user,
)

urlpatterns = [
    path('manage_peer/', api_v2_manage_peer, name='api_v2_manage_peer'),
    path('manage_dns_record/', api_v2_manage_dns_record, name='api_v2_manage_dns_record'),
    path('peer_list/', api_v2_peer_list, name='api_v2_peer_list'),
    path('peer_detail/', api_v2_peer_detail, name='api_v2_peer_detail'),
    path('peer_invite/', api_v2_peer_invite, name='api_v2_peer_invite'),
    path('peer_traffic/', api_v2_peer_traffic, name='api_v2_peer_traffic'),
    path('wireguard_status/', api_v2_wireguard_status, name='api_v2_wireguard_status'),
    path('manage_cluster/status/', api_v2_manage_cluster_status, name='api_v2_manage_cluster_status'),
    path('manage_cluster/manage_status/', api_v2_manage_cluster_manage_status, name='api_v2_manage_cluster_manage_status'),
    path('manage_gatekeeper/options/', api_v2_gatekeeper_options, name='api_v2_gatekeeper_options'),
    path('manage_gatekeeper/user/', api_v2_gatekeeper_user, name='api_v2_gatekeeper_user'),
    path('manage_gatekeeper/email/', api_v2_gatekeeper_email, name='api_v2_gatekeeper_email'),
    path('manage_gatekeeper/domain/', api_v2_gatekeeper_domain, name='api_v2_gatekeeper_domain'),
    path('manage_gatekeeper/ip/', api_v2_gatekeeper_ip, name='api_v2_gatekeeper_ip'),
]
