from datetime import time, timedelta
from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from api_v2.models import ApiKey
from app_gateway.models import AccessPolicy, Application, ApplicationHost, ApplicationPolicy, ApplicationRoute, \
    DnsChallengeCredential, SecurityPolicy
from cluster.models import Worker
from dns.models import DNSFilterList, StaticHost
from firewall.models import FirewallRule, FirewallSettings, RedirectRule
from gatekeeper.models import AuthMethod, AuthMethodAllowedDomain, AuthMethodAllowedEmail, GatekeeperGroup, \
    GatekeeperIPAddress, GatekeeperUser
from routing_templates.models import RoutingTemplate
from scheduler.models import ScheduleProfile, ScheduleSlot
from speed_profiles.models import SpeedProfile
from user_manager.models import PeerGroup, UserAcl
from vpn_invite.models import InviteSettings, PeerInvite
from wireguard_peer.tests import create_instance, create_peer


class PageRenderTests(TestCase):
    """Every page an administrator can open must render. Pages that change something on GET are left out."""

    def setUp(self):
        user = User.objects.create_user(username='admin', is_staff=True, is_superuser=True)
        self.user_acl = UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)

        # The new instance form generates its keys with wg, which is not available everywhere
        key_patcher = patch('wireguard.views.subprocess.check_output', return_value=b'fixture-key\n')
        key_patcher.start()
        self.addCleanup(key_patcher.stop)

        self.instance = create_instance(0)
        self.peer = create_peer(self.instance, 'laptop', '10.188.0.2')
        self.peer_ip = self.peer.peerallowedip_set.first()
        self.peer_group = PeerGroup.objects.create(name='Office')
        self.redirect_rule = RedirectRule.objects.create(port=8081, wireguard_instance=self.instance,
                                                         ip_address='10.188.0.2')
        FirewallSettings.objects.create(name='global', last_firewall_reset=timezone.now())
        self.firewall_rule = FirewallRule.objects.create(description='wg0 to internet', in_interface='wg0',
                                                         out_interface='eth0')
        self.static_host = StaticHost.objects.create(hostname='app.example.test', ip_address='10.20.30.40')
        self.filter_list = DNSFilterList.objects.create(name='ads', description='Ads',
                                                        list_url='https://lists.example.test/ads.txt')
        self.routing_template = RoutingTemplate.objects.create(wireguard_instance=self.instance, name='Default',
                                                               route_type='default')
        self.speed_profile = SpeedProfile.objects.create(name='10 Mbit', download_limit=10)
        self.schedule_profile = ScheduleProfile.objects.create(name='Business Hours')
        self.schedule_slot = ScheduleSlot.objects.create(
            profile=self.schedule_profile, start_weekday=0, end_weekday=0, start_time=time(8, 0), end_time=time(18, 0),
        )

        self.gatekeeper_user = GatekeeperUser.objects.create(username='alice', email='alice@example.test')
        self.gatekeeper_group = GatekeeperGroup.objects.create(display_name='Staff')
        self.auth_method = AuthMethod.objects.create(display_name='Local Password', auth_type='local_password')
        self.oidc_method = AuthMethod.objects.create(display_name='Company SSO', auth_type='oidc')
        self.ip_method = AuthMethod.objects.create(display_name='Office IPs', auth_type='ip_address')
        self.auth_domain = AuthMethodAllowedDomain.objects.create(auth_method=self.oidc_method, domain='example.test')
        self.auth_email = AuthMethodAllowedEmail.objects.create(auth_method=self.oidc_method,
                                                                email='contractor@example.test')
        self.gatekeeper_ip = GatekeeperIPAddress.objects.create(auth_method=self.ip_method, address='10.0.0.0',
                                                                prefix_length=8, action='allow')

        self.dns_credential = DnsChallengeCredential.objects.create(
            display_name='Cloudflare', provider='cloudflare', credentials={'api_token': 'x' * 40},
        )
        self.application = Application.objects.create(display_name='Dashboard', upstream='http://10.0.0.20:8080')
        self.application_host = ApplicationHost.objects.create(application=self.application,
                                                               hostname='dashboard.example.test')
        self.access_policy = AccessPolicy.objects.create(display_name='Staff', policy_type='protected')
        self.application_policy = ApplicationPolicy.objects.create(application=self.application,
                                                                   default_policy=self.access_policy)
        self.application_route = ApplicationRoute.objects.create(
            application=self.application, display_name='Admin', path_prefix='/admin', policy=self.access_policy,
            order=0,
        )

        SecurityPolicy.objects.create(application=self.application)

        self.worker = Worker.objects.create(name='node-a', hostname='node-a.example.test')
        self.api_key = ApiKey.objects.create(name='monitoring')
        InviteSettings.objects.create(invite_url='https://vpn.example.test/invite/')
        self.invite = PeerInvite.objects.create(
            peer=self.peer, invite_password='fixture', invite_expiration=timezone.now() + timedelta(minutes=30),
        )

    def assert_pages_render(self, urls, client=None):
        client = client or self.client
        for url in urls:
            with self.subTest(url=url):
                response = client.get(url)
                self.assertEqual(response.status_code, 200, f'{url} answered {response.status_code}')

    def test_server_and_peer_pages(self):
        self.assert_pages_render([
            '/status/',
            '/server/list/',
            f'/server/detail/?uuid={self.instance.uuid}',
            '/server/manage/?action=create',
            f'/server/manage/?uuid={self.instance.uuid}',
            '/peer/list/',
            f'/peer/list/?uuid={self.instance.uuid}',
            f'/peer/manage/?peer={self.peer.uuid}',
            f'/peer/manage_ip_address/?peer={self.peer.uuid}',
            f'/peer/manage_ip_address/?ip={self.peer_ip.uuid}',
            f'/peer/schedule_profile/?peer={self.peer.uuid}',
            *[f'/peer/edit/?peer={self.peer.uuid}&group={group}'
              for group in ('name', 'keepalive', 'keys', 'endpoint', 'speed')],
        ])

    def test_user_pages(self):
        self.assert_pages_render([
            '/user/list/',
            '/user/manage/',
            f'/user/manage/?uuid={self.user_acl.uuid}',
            '/user/peer-group/list/',
            '/user/peer-group/manage/',
            f'/user/peer-group/manage/?uuid={self.peer_group.uuid}',
        ])

    def test_firewall_and_dns_pages(self):
        self.assert_pages_render([
            '/firewall/port_forward/',
            '/firewall/manage_port_forward_rule/',
            f'/firewall/manage_port_forward_rule/?uuid={self.redirect_rule.uuid}',
            '/firewall/rule_list/',
            '/firewall/manage_firewall_rule/',
            f'/firewall/manage_firewall_rule/?uuid={self.firewall_rule.uuid}',
            '/firewall/firewall_settings/',
            '/dns/',
            '/dns/manage_static_host/',
            f'/dns/manage_static_host/?uuid={self.static_host.uuid}',
            '/dns/manage_settings/',
            '/dns/manage_filter_list/',
            f'/dns/manage_filter_list/?uuid={self.filter_list.uuid}',
        ])

    def test_routing_speed_and_scheduler_pages(self):
        self.assert_pages_render([
            '/routing-templates/list/',
            '/routing-templates/manage/',
            f'/routing-templates/manage/?uuid={self.routing_template.uuid}',
            '/speed_profiles/',
            '/speed_profiles/manage/',
            f'/speed_profiles/manage/?uuid={self.speed_profile.uuid}',
            f'/speed_profiles/delete/?uuid={self.speed_profile.uuid}',
            '/scheduler/profile/list/',
            '/scheduler/profile/manage/',
            f'/scheduler/profile/manage/?uuid={self.schedule_profile.uuid}',
            f'/scheduler/profile/delete/?uuid={self.schedule_profile.uuid}',
            f'/scheduler/slot/manage/?profile_uuid={self.schedule_profile.uuid}',
            f'/scheduler/slot/manage/?uuid={self.schedule_slot.uuid}',
            f'/scheduler/slot/delete/?uuid={self.schedule_slot.uuid}',
        ])

    def test_gatekeeper_pages(self):
        objects_by_path = {
            'user': self.gatekeeper_user,
            'group': self.gatekeeper_group,
            'auth_method': self.auth_method,
            'domain': self.auth_domain,
            'email': self.auth_email,
            'ip': self.gatekeeper_ip,
        }
        urls = [f'/gatekeeper/?tab={tab}' for tab in ('auth_methods', 'users', 'groups')]
        for path, gatekeeper_object in objects_by_path.items():
            urls += [
                f'/gatekeeper/{path}/manage/?uuid={gatekeeper_object.uuid}',
                f'/gatekeeper/{path}/delete/?uuid={gatekeeper_object.uuid}',
            ]
        urls += ['/gatekeeper/user/manage/', '/gatekeeper/group/manage/', '/gatekeeper/auth_method/manage/']
        self.assert_pages_render(urls)

    def test_app_gateway_pages(self):
        application_uuid = self.application.uuid
        self.assert_pages_render([
            *[f'/app_gateway/?tab={tab}' for tab in ('applications', 'policies', 'dns_credentials')],
            '/app_gateway/application/manage/',
            f'/app_gateway/application/manage/?uuid={application_uuid}',
            f'/app_gateway/application/view/?uuid={application_uuid}',
            f'/app_gateway/application/delete/?uuid={application_uuid}',
            f'/app_gateway/host/manage/?application_uuid={application_uuid}',
            f'/app_gateway/host/manage/?uuid={self.application_host.uuid}',
            f'/app_gateway/host/delete/?uuid={self.application_host.uuid}',
            '/app_gateway/policy/select-type/',
            '/app_gateway/policy/manage/?policy_type=protected',
            f'/app_gateway/policy/manage/?uuid={self.access_policy.uuid}',
            f'/app_gateway/policy/delete/?uuid={self.access_policy.uuid}',
            f'/app_gateway/app_policy/manage/?uuid={self.application_policy.uuid}',
            f'/app_gateway/app_policy/delete/?uuid={self.application_policy.uuid}',
            f'/app_gateway/route/manage/?application_uuid={application_uuid}',
            f'/app_gateway/route/manage/?uuid={self.application_route.uuid}',
            f'/app_gateway/route/delete/?uuid={self.application_route.uuid}',
            '/app_gateway/security_policy/manage/',
            f'/app_gateway/security_policy/manage/?application_uuid={application_uuid}',
            f'/app_gateway/security_policy/delete/?application_uuid={application_uuid}',
            '/app_gateway/dns_credential/manage/',
            f'/app_gateway/dns_credential/manage/?uuid={self.dns_credential.uuid}',
            f'/app_gateway/dns_credential/delete/?uuid={self.dns_credential.uuid}',
        ])

    def test_cluster_invite_and_api_pages(self):
        self.assert_pages_render([
            '/cluster/',
            '/cluster/settings/',
            f'/cluster/worker/manage/?uuid={self.worker.uuid}',
            f'/cluster/worker/view/?uuid={self.worker.uuid}',
            '/vpn_invite/',
            '/vpn_invite/settings/',
            '/vpn_invite/smtp_settings/',
            '/manage_api/v2/list/',
            '/manage_api/v2/manage/',
            f'/manage_api/v2/manage/?uuid={self.api_key.uuid}',
            '/manage_api/v2/docs/',
        ])

    def test_public_pages(self):
        self.client.logout()
        self.assert_pages_render([
            '/accounts/login/',
            f'/invite/?token={self.invite.uuid}',
        ])

    def test_admin_pages(self):
        urls = [reverse('admin:index')]
        for model in admin.site._registry:
            app_label, model_name = model._meta.app_label, model._meta.model_name
            urls += [
                reverse(f'admin:{app_label}_{model_name}_changelist'),
                reverse(f'admin:{app_label}_{model_name}_add'),
            ]
        self.assert_pages_render(urls)
