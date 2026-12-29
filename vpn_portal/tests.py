import base64
import hashlib
import itertools
import os
import tempfile
from datetime import datetime, time, timedelta, timezone as dt_timezone
from unittest.mock import patch

from django.contrib.auth.models import User
from django.http import JsonResponse
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from gatekeeper.models import AuthMethod, GatekeeperGroup, GatekeeperUser
from routing_templates.models import RoutingTemplate
from scheduler.models import ScheduleProfile, ScheduleSlot
from speed_profiles.models import SpeedProfile
from user_manager.models import UserAcl
from vpn_portal import functions
from vpn_portal.access import get_access_window, get_credential_fingerprint, get_session_expiry
from vpn_portal.forms import VpnProfileForm
from vpn_portal.models import PortalLogin, VpnDevice, VpnProfile, VpnSession
from wireguard.models import Peer, PeerGroup
from wireguard_peer.tests import create_instance, create_peer
from wireguard_tools.views import export_wireguard_configuration


class VpnPortalTestCase(TestCase):
    def setUp(self):
        self.instance = create_instance(0)
        self.email_method = AuthMethod.objects.create(display_name='Email Code', auth_type='email_code')
        self.email_method.allowed_domains.create(domain='example.test')
        self.routing_template = RoutingTemplate.objects.create(
            wireguard_instance=self.instance, name='Servers', route_type='custom', custom_routes='10.50.0.0/24',
            enforce_route_policy=True,
        )
        self.speed_profile = SpeedProfile.objects.create(name='10 Mbit', download_limit=10)
        self.peer_group = PeerGroup.objects.create(name='Staff')
        self.profile = self.create_profile(
            'staff', address_pool='10.188.0.8/30', routing_template=self.routing_template,
            speed_profile=self.speed_profile, peer_group=self.peer_group,
        )

        # Keys, interface and firewall commands are not available everywhere
        self.applied = []
        key_number = itertools.count(1)
        self.start_patch(patch(
            'wireguard_peer.functions.subprocess.check_output',
            side_effect=lambda *args, **kwargs: f'fixture-key-{next(key_number)}\n'.encode(),
        ))
        self.wireguard = self.start_patch(
            patch.object(functions, 'apply_instances', side_effect=self.apply_instances)
        )
        self.firewall = self.start_patch(
            patch.object(functions, 'apply_firewall', side_effect=lambda: self.record('firewall'))
        )

    def apply_instances(self, instances):
        # Nothing is reloaded without instances
        return self.record('wireguard') if list(instances) else []

    def start_patch(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def create_profile(self, slug, **options):
        profile = VpnProfile.objects.create(
            name=slug.title(), slug=slug, wireguard_instance=self.instance, **options
        )
        profile.methods.add(self.email_method)
        return profile

    def create_device(self, name='laptop', profile=None, status='approved'):
        return VpnDevice.objects.create(
            profile=profile or self.profile, owner_type='email', owner='alice@example.test', name=name, status=status
        )

    def record(self, step):
        """Keep the state of the peers at the moment each step runs."""
        self.applied.append((step, {peer.pk: peer.enabled for peer in Peer.objects.all()}))
        return []


class PeerActivationTests(VpnPortalTestCase):
    def exported_peers(self):
        with tempfile.TemporaryDirectory() as config_dir:
            cluster_dir = os.path.join(config_dir, 'cluster')
            with patch('wireguard_tools.views.WIREGUARD_CONFIG_DIR', config_dir), \
                    patch('wireguard_tools.views.CLUSTER_WIREGUARD_CONFIG_DIR', cluster_dir), \
                    patch('wireguard_tools.functions.WIREGUARD_CONFIG_DIR', config_dir), \
                    patch('wireguard_tools.functions.CLUSTER_WIREGUARD_CONFIG_DIR', cluster_dir):
                export_wireguard_configuration()
            with open(os.path.join(config_dir, 'wg0.conf')) as config_file:
                return config_file.read()

    def test_peer_is_exported_only_without_any_block(self):
        peer = create_peer(self.instance, 'laptop', '10.188.0.8')
        self.assertIn('10.188.0.8/32', self.exported_peers())
        for field in ('disabled_by_session', 'disabled_by_schedule', 'suspended'):
            with self.subTest(field=field):
                Peer.objects.filter(pk=peer.pk).update(**{field: True})
                self.assertNotIn('10.188.0.8/32', self.exported_peers())
                Peer.objects.filter(pk=peer.pk).update(**{field: False})

    def test_ending_a_session_keeps_the_manual_suspension(self):
        device = self.create_device()
        peer = functions.create_device_peer(device)[0]
        Peer.objects.filter(pk=peer.pk).update(suspended=True, disabled_by_session=False)
        VpnSession.objects.create(
            profile=self.profile, device=device, owner=device.owner, device_name=device.name,
            expires_at=timezone.now() + timedelta(hours=1),
        )
        ended_count, errors = functions.end_sessions(self.profile.sessions.all(), 'expired')
        self.assertEqual((ended_count, errors), (1, []))
        peer.refresh_from_db()
        self.assertTrue(peer.suspended)
        self.assertTrue(peer.disabled_by_session)


class DevicePeerTests(VpnPortalTestCase):
    def test_peer_follows_the_profile(self):
        peer, message = functions.create_device_peer(self.create_device())
        self.assertIsNotNone(peer, message)
        self.assertEqual(peer.main_addresses, ['10.188.0.8/32'])
        self.assertEqual(peer.routing_template, self.routing_template)
        self.assertEqual(peer.speed_profile, self.speed_profile)
        self.assertIn(peer, self.peer_group.peer.all())
        self.assertFalse(peer.enabled)

    def test_full_network_refuses_new_devices(self):
        for number in range(4):
            self.assertIsNotNone(functions.create_device_peer(self.create_device(f'device-{number}'))[0])
        device = self.create_device('one-too-many')
        peer, message = functions.create_device_peer(device)
        self.assertIsNone(peer)
        self.assertIn('No IP addresses are available', message)
        self.assertEqual(Peer.objects.count(), 4)

    def test_only_approved_devices_receive_a_peer(self):
        for status in ('pending', 'denied', 'blocked'):
            with self.subTest(status=status):
                self.assertIsNone(functions.create_device_peer(self.create_device(status, status=status))[0])
        self.assertFalse(Peer.objects.exists())


class ProfileMethodsFormTests(VpnPortalTestCase):
    def test_combinations_of_methods_and_groups(self):
        methods = {
            auth_type: AuthMethod.objects.create(display_name=auth_type, auth_type=auth_type)
            for auth_type in ('local_password', 'totp', 'oidc', 'ip_address')
        }
        methods['email_code'] = self.email_method
        group = GatekeeperGroup.objects.create(display_name='Staff')
        for auth_types, has_group, invalid_fields in (
            (['local_password'], True, set()),
            (['local_password', 'totp'], True, set()),
            (['oidc'], False, set()),
            (['email_code', 'totp'], False, set()),
            ([], False, {'methods'}),
            (['totp'], False, {'methods'}),
            (['oidc', 'ip_address'], False, {'methods'}),
            (['oidc', 'email_code'], False, {'methods'}),
            (['local_password', 'oidc'], True, {'methods'}),
            (['local_password'], False, {'groups'}),
            (['oidc'], True, {'groups'}),
        ):
            with self.subTest(auth_types=auth_types, has_group=has_group):
                form = VpnProfileForm({
                    'name': 'Other', 'slug': 'other', 'active': 'on', 'wireguard_instance': self.instance.pk,
                    'methods': [methods[auth_type].pk for auth_type in auth_types],
                    'groups': [group.pk] if has_group else [],
                    'session_duration': 12, 'suspend_mode': 'suspend', 'device_limit': 1,
                })
                form.is_valid()
                self.assertEqual(set(form.errors), invalid_fields)


class ReservedNetworkTests(VpnPortalTestCase):
    def form_errors(self, address_pool):
        form = VpnProfileForm({
            'name': 'Other', 'slug': 'other', 'active': 'on', 'wireguard_instance': self.instance.pk,
            'methods': [self.email_method.pk], 'session_duration': 12, 'suspend_mode': 'suspend',
            'address_pool': address_pool, 'device_limit': 1,
        })
        form.is_valid()
        return set(form.errors)

    def test_automatic_address_skips_the_reserved_network(self):
        for host in range(2, 8):
            create_peer(self.instance, f'peer-{host}', f'10.188.0.{host}')
        self.assertEqual(self.instance.next_available_ip_address, '10.188.0.12')
        # The administrator can still choose one of them
        self.assertTrue(self.instance.check_available_ip_address('10.188.0.8'))

    def test_invalid_networks_are_refused(self):
        for address_pool in ('10.189.0.0/30', '10.188.0.0/23', '10.188.0.0/28', '10.188.0.17/28', 'office'):
            with self.subTest(address_pool=address_pool):
                self.assertEqual(self.form_errors(address_pool), {'address_pool'})
        self.assertEqual(self.form_errors('10.188.0.16/28'), set())


class FirewallOrderTests(VpnPortalTestCase):
    def test_firewall_is_applied_while_the_new_peer_is_disabled(self):
        peer = functions.create_device_peer(self.create_device())[0]
        self.assertEqual(self.applied, [('firewall', {peer.pk: False})])

    def test_firewall_failure_leaves_no_peer(self):
        self.firewall.side_effect = None
        self.firewall.return_value = ['iptables failed']
        device = self.create_device()
        self.assertEqual(
            functions.create_device_peer(device), (None, 'The firewall rules for this device could not be applied.')
        )
        device.refresh_from_db()
        self.assertIsNone(device.peer)
        self.assertFalse(Peer.objects.exists())

    def test_firewall_is_applied_after_a_peer_is_deleted(self):
        profile = self.create_profile('temporary', suspend_mode='delete')
        device = self.create_device(profile=profile)
        peer = functions.create_device_peer(device)[0]
        VpnSession.objects.create(
            profile=profile, device=device, owner=device.owner, device_name=device.name,
            expires_at=timezone.now() + timedelta(hours=1),
        )
        self.applied.clear()
        functions.end_sessions(profile.sessions.all(), 'expired')
        self.assertEqual(self.applied, [('wireguard', {peer.pk: False}), ('firewall', {})])
        device.refresh_from_db()
        self.assertEqual(device.status, 'approved')


class DeviceRequestPermissionTests(VpnPortalTestCase):
    def setUp(self):
        super().setUp()
        self.device = self.create_device('tablet', status='pending')
        self.instance_group = PeerGroup.objects.create(name='Instance')
        self.instance_group.server_instance.add(self.instance)
        self.other_group = PeerGroup.objects.create(name='Other')

    def login(self, user_level, *peer_groups):
        user = User.objects.create_user(username=f'user-{User.objects.count()}')
        user_acl = UserAcl.objects.create(user=user, user_level=user_level)
        user_acl.peer_groups.set(peer_groups)
        self.client.force_login(user)

    def decide(self, action):
        VpnDevice.objects.filter(pk=self.device.pk).update(status='pending', decided_by=None)
        self.client.post(f'/vpn_portal/device/update/?uuid={self.device.uuid}', {'action': action})
        self.device.refresh_from_db()
        return self.device.status

    def sees_request(self):
        return b'tablet' in self.client.get('/vpn_portal/?tab=requests').content

    def test_managers_with_access_decide_the_request(self):
        for peer_groups in ((), (self.peer_group,), (self.instance_group,)):
            with self.subTest(peer_groups=peer_groups):
                VpnDevice.objects.filter(pk=self.device.pk).update(status='pending')
                self.login(30, *peer_groups)
                self.assertTrue(self.sees_request())
                self.assertEqual(self.decide('approve'), 'approved')
                self.assertIsNotNone(self.device.decided_by)
                self.assertEqual(self.decide('deny'), 'denied')

    def test_manager_of_another_group_has_no_access(self):
        self.login(30, self.other_group)
        self.assertFalse(self.sees_request())
        self.assertEqual(self.decide('approve'), 'pending')

    def test_lower_levels_cannot_decide(self):
        for user_level, sees_request in ((20, True), (10, False)):
            with self.subTest(user_level=user_level):
                self.login(user_level)
                self.assertEqual(self.sees_request(), sees_request)
                self.assertEqual(self.decide('approve'), 'pending')


class PortalPageTestCase(VpnPortalTestCase):
    token_number = itertools.count(1)

    def sign_in(self, profile=None, owner_type='email', owner='alice@example.test', method='email_code', login_at=None):
        """Finished login of the portal in the browser of the test. The time of the login is a timestamp."""
        profile = profile or self.profile
        login_at = datetime.fromtimestamp(login_at, tz=dt_timezone.utc) if login_at else timezone.now()
        token = f'token-{next(self.token_number)}'
        self.client.cookies[f'vpn_portal_{profile.slug}'] = token
        return PortalLogin.objects.create(
            profile=profile, token_hash=hashlib.sha256(token.encode()).hexdigest(), owner_type=owner_type, owner=owner,
            method=method, client_ip='203.0.113.5', login_at=login_at, expires_at=timezone.now() + timedelta(hours=1),
            credential=get_credential_fingerprint(profile, owner_type, owner),
        )

    def open_page(self, profile=None, **fields):
        self.sign_in(profile, **fields)
        return self.client.get((profile or self.profile).portal_path)

    def act(self, path, data=None, profile=None, **fields):
        """Change made in the portal. Returns the page shown after it, or the answer when it is not a redirect."""
        self.sign_in(profile, **fields)
        response = self.client.post(f'{(profile or self.profile).portal_path}{path}/', data or {})
        return self.open_page(profile, **fields) if response.status_code == 302 else response

    def act_on(self, device, action, **fields):
        return self.act(f'devices/{device.uuid}/{action}', profile=device.profile, **fields)

    def add(self, name='laptop', profile=None, **fields):
        self.act('devices/add', {'name': name}, profile=profile, **fields)
        return VpnDevice.objects.filter(name=name, profile=profile or self.profile).first()


class IdentityTests(PortalPageTestCase):
    def assert_refused(self):
        response = self.client.get(self.profile.portal_path)
        self.assertRedirects(response, f'{self.profile.portal_path}login/', fetch_redirect_response=False)

    def test_login_opens_the_page(self):
        response = self.open_page()
        self.assertContains(response, 'alice@example.test')
        self.assertIn('no-store', response.headers['Cache-Control'])

    def test_only_a_finished_login_of_the_profile_is_accepted(self):
        now = timezone.now()
        for name, changes in (
            ('not finished', {'login_at': None}),
            ('waiting for the TOTP', {'login_at': None, 'waiting_totp': True}),
            ('expired', {'expires_at': now}),
            ('another browser', {'token_hash': 'another'}),
            ('other credentials', {'credential': 'another'}),
            ('another profile', {'profile': self.create_profile('other')}),
        ):
            with self.subTest(name):
                portal_login = self.sign_in()
                PortalLogin.objects.filter(pk=portal_login.pk).update(**changes)
                self.assert_refused()

    def test_users_of_the_panel_and_headers_are_not_an_identity(self):
        self.client.force_login(User.objects.create_superuser('admin'))
        response = self.client.get(self.profile.portal_path, headers={
            'X-Auth-User': 'alice', 'X-Auth-Email': 'alice@example.test',
        })
        self.assertRedirects(response, f'{self.profile.portal_path}login/', fetch_redirect_response=False)

    def test_inactive_profile_and_refused_account_are_denied(self):
        self.sign_in(owner='mallory@other.test')
        self.assert_refused()
        VpnProfile.objects.filter(pk=self.profile.pk).update(active=False)
        self.assertEqual(self.open_page().status_code, 403)


class DeviceRegistrationTests(PortalPageTestCase):
    def test_limit_and_approval(self):
        for options, statuses in (
            ({}, ['approved', None]),
            ({'device_limit': 2}, ['approved', 'approved', None]),
            ({'device_limit': 0}, ['approved', 'approved', 'approved']),
            ({'allow_device_requests': True}, ['approved', 'pending', None]),
            ({'approve_first_device': True}, ['pending', None]),
            ({'approve_first_device': True, 'device_limit': 0}, ['pending', None]),
        ):
            with self.subTest(options=options):
                profile = self.create_profile(f'profile-{VpnProfile.objects.count()}', **options)
                results = []
                for number in range(len(statuses)):
                    device = self.add(f'device-{number}', profile=profile)
                    results.append(device.status if device else None)
                self.assertEqual(results, statuses)

    def test_limit_belongs_to_each_account(self):
        self.assertIsNotNone(self.add('laptop'))
        self.assertIsNotNone(self.add('phone', owner='bob@example.test'))

    def test_request_has_no_peer_until_it_is_approved(self):
        profile = self.create_profile('requests', approve_first_device=True)
        device = self.add(profile=profile)
        self.act_on(device, 'connect')
        self.assertEqual(self.act_on(device, 'configuration').status_code, 403)
        self.assertFalse(Peer.objects.exists())
        VpnDevice.objects.filter(pk=device.pk).update(status='approved')
        self.act_on(device, 'connect')
        self.assertTrue(Peer.objects.get().enabled)

    def test_blocked_device_cannot_be_exchanged(self):
        profile = self.create_profile('blocked', device_limit=0)
        device = self.add(profile=profile)
        VpnDevice.objects.filter(pk=device.pk).update(status='blocked')
        self.act_on(device, 'remove')
        self.assertTrue(VpnDevice.objects.filter(pk=device.pk).exists())
        self.assertEqual(self.add('phone', profile=profile).status, 'pending')

    def test_removal_can_be_left_to_the_administrators(self):
        profile = self.create_profile('kept', device_limit=1, allow_device_requests=True, prevent_device_removal=True)
        device = self.add(profile=profile)
        request = self.add('phone', profile=profile)
        self.assertEqual(request.status, 'pending')
        self.act_on(device, 'remove')
        self.act_on(request, 'remove')
        self.assertEqual(list(profile.devices.all()), [device])
        self.assertNotContains(self.open_page(profile), f'devices/{device.uuid}/remove/')
        VpnProfile.objects.filter(pk=profile.pk).update(prevent_device_removal=False)
        self.assertContains(self.open_page(profile), f'devices/{device.uuid}/remove/')
        self.act_on(device, 'remove')
        self.assertFalse(Peer.objects.exists())

    def test_name_cannot_add_lines_to_the_configuration(self):
        for name in ('laptop\nPostUp = id', 'laptop\n', '[Peer]', ''):
            with self.subTest(name=name):
                self.act('devices/add', {'name': name})
                self.assertFalse(VpnDevice.objects.exists() and '\n' in VpnDevice.objects.first().name)
                self.assertFalse(VpnDevice.objects.filter(name__contains='[').exists())
                VpnDevice.objects.all().delete()
        device = VpnDevice.objects.create(
            profile=self.profile, owner_type='email', owner='a\n[Peer]@example.test', name='x', status='approved'
        )
        self.assertNotIn('\n', functions.create_device_peer(device)[0].name)


class SessionExpiryTests(PortalPageTestCase):
    def moment(self, day, hour):
        """Day of a week that starts on Monday, 2027-01-04."""
        return timezone.make_aware(datetime(2027, 1, 4 + day, hour))

    def create_schedule(self, *slots, active=True):
        schedule = ScheduleProfile.objects.create(name='Office hours', active=active)
        for start_weekday, start_hour, end_weekday, end_hour in slots:
            ScheduleSlot.objects.create(
                profile=schedule, start_weekday=start_weekday, start_time=time(start_hour),
                end_weekday=end_weekday, end_time=time(end_hour),
            )
        return schedule

    def test_session_ends_at_the_first_limit(self):
        schedule = self.create_schedule((0, 8, 0, 18), (1, 8, 1, 18))
        now = self.moment(0, 12)
        for options, expires_at in (
            ({}, self.moment(0, 23)),
            ({'schedule_profile': schedule}, self.moment(0, 18)),
            ({'valid_to': self.moment(0, 15)}, self.moment(0, 15)),
            ({'schedule_profile': schedule, 'valid_to': self.moment(0, 20)}, self.moment(0, 18)),
            ({'schedule_profile': schedule, 'session_duration': 2}, self.moment(0, 13)),
        ):
            with self.subTest(options=options):
                profile = VpnProfile(**options)
                self.assertEqual(get_session_expiry(profile, self.moment(0, 11), now), expires_at)

    def test_session_ends_when_the_account_expires(self):
        now = timezone.now()
        email_end, domain_end = now + timedelta(hours=1), now + timedelta(hours=3)
        self.email_method.allowed_domains.update(valid_to=domain_end)
        self.email_method.allowed_emails.create(email='alice@example.test', valid_to=email_end)
        for owner, expires_at in (('alice@example.test', email_end), ('bob@example.test', domain_end)):
            self.add(owner=owner)
            self.assertEqual(VpnSession.objects.get(owner=owner).expires_at, expires_at)

    def test_closed_access_tells_when_it_opens(self):
        schedule = self.create_schedule((0, 8, 0, 18), (4, 22, 5, 6), (6, 20, 0, 2))
        for options, now, is_open, change in (
            ({'schedule_profile': schedule}, self.moment(0, 7), False, self.moment(0, 8)),
            ({'schedule_profile': schedule}, self.moment(0, 8), True, self.moment(0, 18)),
            ({'schedule_profile': schedule}, self.moment(0, 18), False, self.moment(4, 22)),
            ({'schedule_profile': schedule}, self.moment(5, 3), True, self.moment(5, 6)),
            # An interval that goes through the end of the week
            ({'schedule_profile': schedule}, self.moment(6, 21), True, self.moment(7, 2)),
            ({'schedule_profile': schedule}, self.moment(0, 1), True, self.moment(0, 2)),
            ({'valid_from': self.moment(2, 0)}, self.moment(0, 9), False, self.moment(2, 0)),
            ({'schedule_profile': schedule, 'valid_from': self.moment(2, 0)}, self.moment(0, 9), False,
             self.moment(4, 22)),
            ({'schedule_profile': schedule, 'valid_to': self.moment(1, 0)}, self.moment(0, 19), False, None),
            ({'valid_to': self.moment(0, 9)}, self.moment(0, 9), False, None),
        ):
            with self.subTest(options=options, now=now):
                window = get_access_window(VpnProfile(**options), now)
                self.assertEqual((window.is_open, window.closes_at or window.opens_at), (is_open, change))
                if not is_open:
                    self.assertIsNone(get_session_expiry(VpnProfile(**options), now, now))

    def test_schedules_without_a_limit(self):
        whole_week = self.create_schedule((0, 0, 0, 0))
        joined_slots = self.create_schedule((0, 8, 0, 12), (0, 12, 0, 18))
        inactive = self.create_schedule((0, 8, 0, 9), active=False)
        now = self.moment(0, 10)
        for schedule, closes_at in (
            (whole_week, None), (joined_slots, self.moment(0, 18)), (inactive, None), (self.create_schedule(), None),
        ):
            window = get_access_window(VpnProfile(schedule_profile=schedule), now)
            self.assertEqual((window.is_open, window.closes_at), (True, closes_at))

    def test_only_a_new_login_extends_the_session(self):
        login_at = int(timezone.now().timestamp()) - 3600
        device = self.add(login_at=login_at)
        session = device.active_session
        self.assertEqual(int(session.expires_at.timestamp()), login_at + 12 * 3600)
        for path in ('renew', f'devices/{device.uuid}/connect'):
            self.act(path, login_at=login_at)
            session.refresh_from_db()
            self.assertEqual(int(session.expires_at.timestamp()), login_at + 12 * 3600)
        self.act('renew', login_at=login_at + 3600)
        session.refresh_from_db()
        self.assertEqual(int(session.expires_at.timestamp()), login_at + 13 * 3600)
        # An older login, in another browser, does not shorten it
        self.act_on(device, 'connect', login_at=login_at)
        session.refresh_from_db()
        self.assertEqual(int(session.expires_at.timestamp()), login_at + 13 * 3600)
        self.assertEqual(VpnSession.objects.count(), 1)

    def test_old_login_and_closed_access_do_not_connect(self):
        device = self.create_device()
        self.act_on(device, 'connect', login_at=int(timezone.now().timestamp()) - 12 * 3600 - 1)
        self.assertFalse(VpnSession.objects.exists())
        VpnProfile.objects.update(valid_from=timezone.now() + timedelta(days=1))
        self.act_on(device, 'connect')
        self.assertFalse(VpnSession.objects.exists())
        self.assertContains(self.open_page(), 'It will be available again on')

    def test_session_ended_by_the_administrator_needs_a_new_login(self):
        login_at = int(timezone.now().timestamp()) - 60
        device = self.add(login_at=login_at)
        functions.end_sessions(self.profile.sessions.all(), 'ended_by_admin')
        self.act_on(device, 'connect', login_at=login_at)
        self.assertIsNone(device.active_session)
        self.act_on(device, 'remove', login_at=login_at)
        self.assertIsNone(self.add(login_at=login_at).active_session)
        self.act_on(VpnDevice.objects.get(), 'connect', login_at=login_at + 120)
        self.assertIsNotNone(VpnDevice.objects.get().active_session)

    def test_login_does_not_undo_a_manual_suspension(self):
        device = self.add()
        functions.end_sessions(self.profile.sessions.all(), 'expired')
        Peer.objects.update(suspended=True)
        self.act_on(device, 'connect')
        self.assertIsNone(device.active_session)
        self.assertTrue(Peer.objects.get().suspended)


class ConfigurationTests(PortalPageTestCase):
    def configuration(self, device, **fields):
        response = self.act_on(device, 'configuration', **fields)
        return response.json().get('configuration') if response.status_code == 200 else None

    def test_configuration_is_available_while_logged_in(self):
        device = self.add()
        response = self.act_on(device, 'configuration')
        self.assertTrue(base64.b64decode(response.json()['qrcode']).startswith(b'\x89PNG'))
        self.assertEqual(response.json()['file_name'], 'staff.conf')
        private_key = Peer.objects.get().private_key
        self.assertIn(f'PrivateKey = {private_key}\n', response.json()['configuration'])
        self.assertEqual(self.configuration(device), response.json()['configuration'])
        self.assertNotIn(private_key.encode(), self.open_page().content)

    def test_configuration_shown_once_is_erased(self):
        VpnProfile.objects.update(show_config_once=True)
        device = self.add()
        self.open_page()
        self.assertIn('PrivateKey = fixture-key', self.configuration(device))
        self.assertEqual(Peer.objects.get().private_key, '')
        self.assertIsNone(self.configuration(device))
        self.act_on(device, 'replace')
        self.assertIn('PrivateKey = fixture-key', self.configuration(device))
        self.assertTrue(Peer.objects.get().enabled)

    def test_suspended_peer_keeps_the_configuration(self):
        device = self.add()
        configuration = self.configuration(device)
        self.act_on(device, 'disconnect')
        self.assertFalse(Peer.objects.get().enabled)
        self.assertEqual(self.configuration(device), configuration)
        self.act_on(device, 'connect')
        self.assertTrue(Peer.objects.get().enabled)
        self.assertEqual(self.configuration(device), configuration)

    def test_deleted_peer_has_a_new_configuration_in_each_session(self):
        profile = self.create_profile('temporary', suspend_mode='delete', approve_first_device=True)
        device = self.create_device(profile=profile)
        self.assertIsNone(self.configuration(device))
        self.act_on(device, 'connect')
        configuration = self.configuration(device)
        self.act_on(device, 'disconnect')
        self.assertFalse(Peer.objects.exists())
        self.assertIsNone(self.configuration(device))
        device.refresh_from_db()
        self.assertEqual(device.status, 'approved')
        self.act_on(device, 'connect')
        self.assertNotEqual(self.configuration(device), configuration)

    def test_peer_that_could_not_be_removed_does_not_return_with_the_same_keys(self):
        profile = self.create_profile('temporary', suspend_mode='delete')
        device = self.add(profile=profile)
        public_key = Peer.objects.get().public_key
        self.wireguard.side_effect = lambda instances: ['wg0: failed']
        self.act_on(device, 'disconnect')
        self.assertEqual(Peer.objects.filter(disabled_by_session=True).count(), 1)
        self.wireguard.side_effect = self.apply_instances
        self.act_on(device, 'connect')
        self.assertNotEqual(Peer.objects.get().public_key, public_key)

    def test_replacing_keeps_the_address_and_the_session(self):
        device = self.add()
        peer = Peer.objects.get()
        self.applied.clear()
        self.act_on(device, 'replace')
        new_peer = Peer.objects.get()
        self.assertEqual((new_peer.pk, new_peer.main_addresses), (peer.pk, peer.main_addresses))
        for field in ('public_key', 'private_key', 'pre_shared_key'):
            self.assertNotEqual(getattr(new_peer, field), getattr(peer, field))
        self.assertIsNotNone(device.active_session)
        self.assertEqual([step for step, peers in self.applied], ['wireguard'])


class PeerIconTests(PortalPageTestCase):
    def setUp(self):
        super().setUp()
        VpnProfile.objects.filter(pk=self.profile.pk).update(icon='crown')
        self.profile.refresh_from_db()
        self.device = self.add()
        self.peers = Peer.objects.filter(vpn_device=self.device)

    def test_peer_created_without_a_session_has_the_icon(self):
        peer, message = functions.create_device_peer(self.create_device('tablet'))
        self.assertEqual(message, '')
        self.assertEqual(peer.icon, 'crown')

    def test_icon_is_applied_again_with_the_configuration(self):
        self.act_on(self.device, 'disconnect')
        for action in ('connect', 'replace'):
            with self.subTest(action):
                self.peers.update(icon='tag')
                self.act_on(self.device, action)
                self.assertEqual(self.peers.get().icon, 'crown')

    def test_saving_the_profile_updates_only_its_peers(self):
        other_peer = create_peer(self.instance, 'other', '10.188.0.77')
        Peer.objects.filter(pk=other_peer.pk).update(icon='tag')
        user = User.objects.create_user('manager')
        UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        form_data = {
            'name': 'Staff', 'slug': 'staff', 'active': 'on', 'wireguard_instance': self.instance.pk,
            'methods': [self.email_method.pk], 'session_duration': 12, 'suspend_mode': 'suspend', 'device_limit': 1,
        }
        # An unknown icon is refused and an empty one is the automatic icon
        for icon, saved_icon in (('diamond', 'diamond'), ('unknown', 'diamond'), ('', '')):
            with self.subTest(icon=icon):
                self.client.post(
                    f"{reverse('manage_vpn_profile')}?uuid={self.profile.uuid}", {**form_data, 'icon': icon}
                )
                self.assertEqual(self.peers.get().icon, saved_icon)
        other_peer.refresh_from_db()
        self.assertEqual(other_peer.icon, 'tag')


class DeviceOwnerTests(PortalPageTestCase):
    def test_other_accounts_cannot_see_or_change_a_device(self):
        device = self.add('secret-laptop')
        # A local user with the same name is another account
        self.profile.methods.add(AuthMethod.objects.create(display_name='Local', auth_type='local_password'))
        group = GatekeeperGroup.objects.create(display_name='Staff')
        group.users.add(GatekeeperUser.objects.create(username='alice@example.test'))
        self.profile.groups.add(group)
        other_policy_owner = {'owner_type': 'username', 'owner': 'alice@example.test', 'method': 'password'}
        for fields in ({'owner': 'bob@example.test'}, other_policy_owner):
            with self.subTest(fields=fields):
                self.assertNotIn(b'secret-laptop', self.open_page(**fields).content)
                for action in ('connect', 'disconnect', 'configuration', 'replace', 'remove'):
                    self.assertEqual(self.act_on(device, action, **fields).status_code, 404)
        peer = Peer.objects.get()
        self.assertEqual(peer, VpnDevice.objects.get().peer)
        self.assertTrue(peer.enabled)

    def test_device_is_not_reached_from_another_profile(self):
        device = self.add()
        other_profile = self.create_profile('other')
        response = self.act(f'devices/{device.uuid}/remove', profile=other_profile)
        self.assertEqual(response.status_code, 404)

    def test_changes_need_post(self):
        device = self.add()
        self.sign_in()
        response = self.client.get(f'{self.profile.portal_path}devices/{device.uuid}/remove/')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(VpnDevice.objects.exists())


class DeviceTrafficTests(PortalPageTestCase):
    def setUp(self):
        super().setUp()
        self.device = self.add()
        # Answers with the file that would be read
        self.start_patch(patch(
            'vpn_portal.views_portal.traffic_history_response',
            side_effect=lambda rrd_path, period: JsonResponse({'file': os.path.basename(rrd_path), 'period': period}),
        ))

    def get_traffic(self, device_uuid=None, profile=None, **fields):
        self.sign_in(profile, **fields)
        return self.client.get(self.traffic_path(device_uuid, profile))

    def traffic_path(self, device_uuid=None, profile=None):
        return f'{(profile or self.profile).portal_path}devices/{device_uuid or self.device.uuid}/traffic/?period=7d'

    def test_owner_reads_the_history_of_the_device(self):
        self.assertContains(self.open_page(), f'{self.profile.portal_path}devices/{self.device.uuid}/traffic/')
        self.assertEqual(self.get_traffic().json(), {'file': f'{self.device.peer.uuid}.rrd', 'period': '7d'})

    def test_other_accounts_and_profiles_have_no_access(self):
        self.assertEqual(self.get_traffic(owner='bob@example.test').status_code, 404)
        self.assertEqual(self.get_traffic(profile=self.create_profile('other')).status_code, 404)

    def test_peers_are_not_reached_by_their_uuid(self):
        other_peer = create_peer(self.instance, 'other', '10.188.0.200')
        for peer in (self.device.peer, other_peer):
            with self.subTest(peer=peer.name):
                self.assertEqual(self.get_traffic(peer.uuid).status_code, 404)

    def test_finished_login_of_the_portal_is_required(self):
        user = User.objects.create_user('admin')
        UserAcl.objects.create(user=user, user_level=50)
        self.client.force_login(user)
        self.client.cookies.pop(f'vpn_portal_{self.profile.slug}', None)
        login_path = f'{self.profile.portal_path}login/'
        self.assertRedirects(self.client.get(self.traffic_path()), login_path)
        portal_login = self.sign_in()
        PortalLogin.objects.filter(pk=portal_login.pk).update(login_at=None)
        self.assertRedirects(self.client.get(self.traffic_path()), login_path)

    def test_only_approved_devices_with_a_peer_have_traffic(self):
        for changes in ({'status': 'blocked'}, {'status': 'pending'}, {'status': 'approved', 'peer': None}):
            with self.subTest(changes=changes):
                VpnDevice.objects.filter(pk=self.device.pk).update(**changes)
                self.assertEqual(self.get_traffic().status_code, 404)
                self.assertNotContains(self.open_page(), 'portal-traffic')


class PeriodicTaskTests(PortalPageTestCase):
    def setUp(self):
        super().setUp()
        self.running_peers = self.start_patch(patch.object(functions.subprocess, 'run'))
        self.running_peers.return_value.stdout = ''

    def process(self):
        self.applied.clear()
        with patch('api.views.get_api_key', return_value='cron-key'):
            return self.client.get('/api/cron/vpn_sessions/?cron_key=cron-key')

    def end_reason(self):
        return VpnSession.objects.latest('created').end_reason

    def test_key_is_required(self):
        self.assertEqual(self.client.get('/api/cron/vpn_sessions/?cron_key=').status_code, 403)

    def test_valid_session_goes_on(self):
        self.add()
        self.assertEqual(self.process().json()['status'], 'success')
        self.assertTrue(Peer.objects.get().enabled)
        self.assertEqual(self.applied, [])

    def test_expired_sessions_reload_each_instance_once(self):
        for number in range(3):
            self.add(f'device-{number}', owner=f'user-{number}@example.test')
        VpnSession.objects.filter(owner__startswith='user-0').update(expires_at=timezone.now())
        self.email_method.allowed_emails.create(email='user-2@example.test')
        self.email_method.allowed_domains.all().delete()
        self.process()
        self.assertEqual(
            list(VpnSession.objects.order_by('owner').values_list('end_reason', flat=True)),
            ['expired', 'access_removed', ''],
        )
        self.assertEqual([step for step, peers in self.applied], ['wireguard'])
        self.assertEqual(sum(self.applied[0][1].values()), 1)

    def test_closed_schedule_ends_the_session(self):
        self.add()
        VpnProfile.objects.update(valid_to=timezone.now())
        self.process()
        self.assertEqual(self.end_reason(), 'expired')

    def test_email_account_that_lost_the_access(self):
        def replace_method():
            other_method = AuthMethod.objects.create(display_name='Other', auth_type='email_code')
            other_method.allowed_domains.create(domain='example.test')
            self.profile.methods.set([other_method])

        totp_method = AuthMethod.objects.create(display_name='TOTP', auth_type='totp')
        for name, change in (
            ('domain removed', lambda: self.email_method.allowed_domains.all().delete()),
            ('method removed', lambda: self.profile.methods.clear()),
            ('method added', lambda: self.profile.methods.add(totp_method)),
            ('profile disabled', lambda: VpnProfile.objects.update(active=False)),
            ('device blocked', lambda: VpnDevice.objects.update(status='blocked')),
            ('method replaced', replace_method),
        ):
            with self.subTest(name):
                self.add()
                change()
                self.process()
                self.assertEqual(self.end_reason(), 'access_removed')
                self.assertFalse(Peer.objects.get().enabled)
                Peer.objects.all().delete()
                VpnSession.objects.all().delete()
                VpnProfile.objects.update(active=True)
                self.profile.methods.set([self.email_method])
                self.email_method.allowed_domains.get_or_create(domain='example.test')

    def test_local_user_that_lost_the_access(self):
        self.profile.methods.set([AuthMethod.objects.create(display_name='Local', auth_type='local_password')])
        group = GatekeeperGroup.objects.create(display_name='Staff')
        self.profile.groups.add(group)
        login = {'owner_type': 'username', 'owner': 'alice', 'method': 'password'}
        for name, change in (
            ('left the group', lambda user: group.users.clear()),
            ('user removed', lambda user: user.delete()),
            ('password changed', lambda user: GatekeeperUser.objects.update(password='changed')),
        ):
            with self.subTest(name):
                user = GatekeeperUser.objects.create(username='alice', password='fixture-hash')
                group.users.add(user)
                self.add(**login)
                self.assertEqual(self.process().json()['refused_sessions'], 0)
                change(user)
                self.process()
                self.assertEqual(self.end_reason(), 'access_removed')
                Peer.objects.all().delete()
                VpnSession.objects.all().delete()
                GatekeeperUser.objects.all().delete()

    def test_disabled_or_expired_account_loses_the_access(self):
        self.profile.methods.add(AuthMethod.objects.create(display_name='Local', auth_type='local_password'))
        group = GatekeeperGroup.objects.create(display_name='Staff')
        self.profile.groups.add(group)
        user = GatekeeperUser.objects.create(username='alice')
        group.users.add(user)
        # The domain of the email stays allowed
        email = self.email_method.allowed_emails.create(email='alice@example.test')
        hour = timedelta(hours=1)
        available = {'enabled': True, 'valid_from': None, 'valid_to': None}
        for entry, login in (
            (user, {'owner_type': 'username', 'owner': 'alice', 'method': 'password'}),
            (email, {}),
        ):
            for change in (
                {'enabled': False}, {'valid_from': timezone.now() + hour}, {'valid_to': timezone.now() - hour},
            ):
                with self.subTest(entry=entry, change=change):
                    entries = type(entry).objects.filter(pk=entry.pk)
                    entries.update(**available)
                    self.add(**login)
                    self.assertEqual(self.process().json()['refused_sessions'], 0)
                    self.assertTrue(Peer.objects.get().enabled)
                    entries.update(**change)
                    self.process()
                    self.assertEqual(self.end_reason(), 'access_removed')
                    self.assertFalse(Peer.objects.get().enabled)
                    self.assertEqual(self.open_page(**login).status_code, 302)
                    Peer.objects.all().delete()
                    VpnSession.objects.all().delete()

    def test_unused_devices_are_removed(self):
        self.profile.device_limit = 0
        self.profile.remove_unused_after = 30
        self.profile.save()
        old = timezone.now() - timedelta(days=31)
        for name in ('connected', 'unused', 'recent', 'blocked'):
            self.add(name)
        VpnSession.objects.exclude(device__name='connected').update(ended_at=old)
        VpnDevice.objects.exclude(name='recent').update(last_used_at=old)
        VpnDevice.objects.filter(name='blocked').update(status='blocked')
        self.assertEqual(self.process().json()['removed_devices'], 1)
        self.assertEqual(
            set(VpnDevice.objects.values_list('name', flat=True)), {'connected', 'recent', 'blocked'}
        )
        self.assertEqual(Peer.objects.count(), 3)
        self.assertEqual([step for step, peers in self.applied], ['wireguard', 'firewall'])

    def test_end_that_could_not_be_applied_is_tried_again(self):
        self.add()
        VpnSession.objects.update(expires_at=timezone.now())
        self.wireguard.side_effect = lambda instances: ['wg0: failed']
        self.assertEqual(self.process().status_code, 500)
        self.wireguard.side_effect = self.apply_instances
        self.running_peers.return_value.stdout = f'{Peer.objects.get().public_key}\n'
        self.process()
        self.assertEqual([step for step, peers in self.applied], ['wireguard'])

    def test_peer_is_only_deleted_after_leaving_the_interface(self):
        self.add(profile=self.create_profile('temporary', suspend_mode='delete'))
        VpnSession.objects.update(expires_at=timezone.now())
        self.wireguard.side_effect = lambda instances: ['wg0: failed']
        self.process()
        self.assertFalse(Peer.objects.get().enabled)
        self.wireguard.side_effect = self.apply_instances
        self.process()
        self.assertFalse(Peer.objects.exists())
        self.assertEqual(VpnDevice.objects.get().status, 'approved')
