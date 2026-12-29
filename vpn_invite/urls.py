from django.urls import path

from vpn_invite.views import view_vpn_invite_list, view_vpn_invite_settings

urlpatterns = [
    path('', view_vpn_invite_list, name='vpn_invite_list'),
    path('settings/', view_vpn_invite_settings, name='vpn_invite_settings'),
]
