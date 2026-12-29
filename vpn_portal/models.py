import uuid

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class VpnProfile(models.Model):
    SUSPEND_MODE_CHOICES = [
        ('suspend', _('Suspend the peer (keeps the configuration)')),
        ('delete', _('Delete the peer (new configuration each time)')),
    ]

    name = models.CharField(max_length=64, unique=True)
    slug = models.SlugField(max_length=64, unique=True)
    active = models.BooleanField(default=True)
    wireguard_instance = models.ForeignKey(
        'wireguard.WireGuardInstance', on_delete=models.PROTECT, related_name='vpn_profiles'
    )
    methods = models.ManyToManyField('gatekeeper.AuthMethod', related_name='vpn_profiles')
    groups = models.ManyToManyField('gatekeeper.GatekeeperGroup', blank=True, related_name='vpn_profiles')

    # Hours, counted from the login
    session_duration = models.PositiveIntegerField(default=12, validators=[MinValueValidator(1)])
    schedule_profile = models.ForeignKey(
        'scheduler.ScheduleProfile', on_delete=models.PROTECT, blank=True, null=True, related_name='vpn_profiles'
    )
    valid_from = models.DateTimeField(blank=True, null=True)
    valid_to = models.DateTimeField(blank=True, null=True)
    suspend_mode = models.CharField(max_length=10, choices=SUSPEND_MODE_CHOICES, default='suspend')

    # Network in CIDR notation, inside the network of the instance
    address_pool = models.CharField(max_length=18, blank=True, default='')
    routing_template = models.ForeignKey(
        'routing_templates.RoutingTemplate', on_delete=models.PROTECT, blank=True, null=True,
        related_name='vpn_profiles'
    )
    speed_profile = models.ForeignKey(
        'speed_profiles.SpeedProfile', on_delete=models.PROTECT, blank=True, null=True, related_name='vpn_profiles'
    )
    peer_group = models.ForeignKey(
        'wireguard.PeerGroup', on_delete=models.SET_NULL, blank=True, null=True, related_name='vpn_profiles'
    )

    # Applied to the peers of the profile. Empty means the automatic icon.
    icon = models.CharField(max_length=64, blank=True, default='')
    # Devices of each account, 0 for no limit
    device_limit = models.PositiveIntegerField(default=1)
    approve_first_device = models.BooleanField(default=False)
    allow_device_requests = models.BooleanField(default=False)
    show_config_once = models.BooleanField(default=False)
    # Removing a device also deletes the traffic history of its peer
    prevent_device_removal = models.BooleanField(default=False)
    # Days, counted from the end of the last session
    remove_unused_after = models.PositiveIntegerField(blank=True, null=True, validators=[MinValueValidator(1)])
    instructions = models.TextField(blank=True, default='')

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def portal_path(self):
        return f'/portal/{self.slug}/'


class VpnDevice(models.Model):
    OWNER_TYPE_CHOICES = [
        ('username', _('Username')),
        ('email', _('Email')),
    ]
    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('approved', _('Approved')),
        ('denied', _('Denied')),
        ('blocked', _('Blocked')),
    ]

    profile = models.ForeignKey(VpnProfile, on_delete=models.CASCADE, related_name='devices')
    # Empty while the device waits for approval, and between sessions when the profile deletes the peers
    peer = models.OneToOneField(
        'wireguard.Peer', on_delete=models.CASCADE, blank=True, null=True, related_name='vpn_device'
    )
    owner_type = models.CharField(max_length=10, choices=OWNER_TYPE_CHOICES)
    owner = models.CharField(max_length=254)
    name = models.CharField(max_length=64)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True, related_name='+'
    )
    decided_at = models.DateTimeField(blank=True, null=True)
    last_used_at = models.DateTimeField(blank=True, null=True)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        ordering = ['owner', 'name']

    def __str__(self):
        return f'{self.owner} - {self.name}'

    @property
    def can_be_removed_by_owner(self):
        """
        A blocked device stays: removing it would let the user add another one in its place. A request can always be
        canceled.
        """
        if self.status == 'pending':
            return True
        return self.status != 'blocked' and not self.profile.prevent_device_removal

    @property
    def active_session(self):
        return self.sessions.filter(ended_at__isnull=True).order_by('-created').first()


class VpnSession(models.Model):
    END_REASON_CHOICES = [
        ('expired', _('Expired')),
        ('disconnected', _('Ended by the user')),
        ('ended_by_admin', _('Ended by an administrator')),
        ('access_removed', _('Access removed')),
        ('device_removed', _('Device removed')),
    ]

    profile = models.ForeignKey(VpnProfile, on_delete=models.CASCADE, related_name='sessions')
    # The history outlives the device, so its owner and name are kept here
    device = models.ForeignKey(VpnDevice, on_delete=models.SET_NULL, blank=True, null=True, related_name='sessions')
    owner = models.CharField(max_length=254)
    device_name = models.CharField(max_length=64)
    login_method = models.CharField(max_length=128, blank=True, default='')
    client_ip = models.GenericIPAddressField(blank=True, null=True)
    # Methods and credentials of the login: the session ends when any of them changes
    credential = models.CharField(max_length=32, blank=True, default='')
    started_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    ended_at = models.DateTimeField(blank=True, null=True)
    end_reason = models.CharField(max_length=20, choices=END_REASON_CHOICES, blank=True, default='')

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        ordering = ['-started_at']
        constraints = [
            models.UniqueConstraint(
                fields=['device'], condition=models.Q(ended_at__isnull=True), name='one_active_session_per_vpn_device'
            ),
        ]

    def __str__(self):
        return f'{self.owner} - {self.device_name}'


class PortalLogin(models.Model):
    """Login of a browser in the page of a profile, from its first step until it expires."""
    profile = models.ForeignKey(VpnProfile, on_delete=models.CASCADE, related_name='logins')
    # The token is only in the cookie of the browser
    token_hash = models.CharField(max_length=64, unique=True)
    owner_type = models.CharField(max_length=10, choices=VpnDevice.OWNER_TYPE_CHOICES, blank=True, default='')
    owner = models.CharField(max_length=254, blank=True, default='')
    method = models.CharField(max_length=20, blank=True, default='')
    client_ip = models.GenericIPAddressField(blank=True, null=True)
    credential = models.CharField(max_length=32, blank=True, default='')
    # Opened to renew the sessions, which are renewed when it is finished
    renewing = models.BooleanField(default=False)
    waiting_totp = models.BooleanField(default=False)
    # Empty until every method of the profile is completed
    login_at = models.DateTimeField(blank=True, null=True)
    expires_at = models.DateTimeField()

    email_code = models.CharField(max_length=6, blank=True, default='')
    code_attempts = models.PositiveIntegerField(default=0)
    oidc_state = models.CharField(max_length=64, blank=True, default='')
    oidc_nonce = models.CharField(max_length=64, blank=True, default='')
    oidc_verifier = models.CharField(max_length=128, blank=True, default='')

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return f'{self.profile} - {self.owner}'


class PortalAttempt(models.Model):
    """Records counted by the limits of the login, deleted after one hour."""
    kind = models.CharField(max_length=20)
    key = models.CharField(max_length=254)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        indexes = [models.Index(fields=['kind', 'key', 'created'], name='portal_attempt_lookup')]
        constraints = [
            models.UniqueConstraint(fields=['key'], condition=models.Q(kind='used_totp'), name='totp_code_used_once'),
        ]

    def __str__(self):
        return f'{self.kind} - {self.key}'
