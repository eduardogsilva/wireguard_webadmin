from django.urls import path

from vpn_portal.views import view_delete_vpn_device, view_delete_vpn_profile, view_end_vpn_session, \
    view_manage_vpn_profile, view_update_vpn_device, view_vpn_portal_list

urlpatterns = [
    path('', view_vpn_portal_list, name='vpn_portal_list'),
    path('profile/manage/', view_manage_vpn_profile, name='manage_vpn_profile'),
    path('profile/delete/', view_delete_vpn_profile, name='delete_vpn_profile'),
    path('device/update/', view_update_vpn_device, name='update_vpn_device'),
    path('device/delete/', view_delete_vpn_device, name='delete_vpn_device'),
    path('session/end/', view_end_vpn_session, name='end_vpn_session'),
]
