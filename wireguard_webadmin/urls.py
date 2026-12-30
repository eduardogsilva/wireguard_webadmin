from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    # Admin
    path('admin/login/', RedirectView.as_view(pattern_name='login')),
    path('admin/', admin.site.urls),

    # Core / entrypoint
    path('', include('wireguard.urls_root')),

    # Auth & users
    path('accounts/', include('accounts.urls')),
    path('user/', include('user_manager.urls')),

    # API
    path('api/', include('api.urls')),
    path('manage_api/v2/', include('api_v2.urls_manage')),

    # Main features
    path('cluster/', include('cluster.urls_manage')),
    path('dns/', include('dns.urls')),
    path('firewall/', include('firewall.urls')),
    path('peer/', include('wireguard_peer.urls')),
    path('routing-templates/', include('routing_templates.urls')),
    path('gatekeeper/', include('gatekeeper.urls')),
    path('app_gateway/', include('app_gateway.urls')),
    path('scheduler/', include('scheduler.urls')),
    path('speed_profiles/', include('speed_profiles.urls')),
    path('server/', include('wireguard.urls')),
    path('tools/', include('wireguard_tools.urls')),
    path('vpn_invite/', include('vpn_invite.urls')),
    path('vpn_portal/', include('vpn_portal.urls')),
    path('portal/', include('vpn_portal.urls_portal')),
    path('invite/', include('vpn_invite_public.urls')),

    # Utilities / misc
    path('console/', include('console.urls')),
    path('rrd/', include('wgrrd.urls')),
    path('change_language/', include('intl_tools.urls')),
]

