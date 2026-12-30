from django.urls import path

from accounts.challenge import view_login_challenge
from vpn_portal.views_login import view_portal_login, view_portal_logout, view_portal_oidc_callback
from vpn_portal.views_portal import (
    view_portal_add_device, view_portal_configuration, view_portal_connect, view_portal_disconnect,
    view_portal_profile, view_portal_remove_device, view_portal_renew, view_portal_replace_configuration,
    view_portal_traffic,
)

urlpatterns = [
    path('<slug:slug>/', view_portal_profile, name='vpn_portal_page'),
    path('oidc/callback/', view_portal_oidc_callback, name='vpn_portal_oidc_callback'),
    path('login/challenge/', view_login_challenge, {'scope': 'portal'}, name='vpn_portal_login_challenge'),
    path('<slug:slug>/login/', view_portal_login, name='vpn_portal_login'),
    path('<slug:slug>/logout/', view_portal_logout, name='vpn_portal_logout'),
    path('<slug:slug>/renew/', view_portal_renew, name='vpn_portal_renew'),
    path('<slug:slug>/devices/add/', view_portal_add_device, name='vpn_portal_add_device'),
    path('<slug:slug>/devices/<uuid:device_uuid>/connect/', view_portal_connect, name='vpn_portal_connect'),
    path('<slug:slug>/devices/<uuid:device_uuid>/disconnect/', view_portal_disconnect, name='vpn_portal_disconnect'),
    path(
        '<slug:slug>/devices/<uuid:device_uuid>/configuration/', view_portal_configuration,
        name='vpn_portal_configuration'
    ),
    path(
        '<slug:slug>/devices/<uuid:device_uuid>/replace/', view_portal_replace_configuration,
        name='vpn_portal_replace_configuration'
    ),
    path('<slug:slug>/devices/<uuid:device_uuid>/traffic/', view_portal_traffic, name='vpn_portal_traffic'),
    path('<slug:slug>/devices/<uuid:device_uuid>/remove/', view_portal_remove_device, name='vpn_portal_remove_device'),
]
