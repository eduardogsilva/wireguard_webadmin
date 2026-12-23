import ipaddress
import re
from urllib.parse import urlparse

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, HTML, Div
from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from app_gateway.dns_providers import DNS_PROVIDERS
from app_gateway.models import (
    Application, ApplicationHost, AccessPolicy, ApplicationPolicy, ApplicationRoute, DnsChallengeCredential,
    SecurityPolicy, acme_challenge_base,
)
from app_gateway.setup_defaults import is_ip_address
from cluster.models import ClusterSettings, Worker

DOMAIN_PATTERN = re.compile(r'^(?=.{1,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$')


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['display_name', 'upstream', 'allow_invalid_cert', 'use_upstream_host', 'serve_on_primary', 'all_workers', 'workers']
        labels = {
            'display_name': _('Name'),
            'upstream': _('Upstream'),
            'allow_invalid_cert': _('Allow invalid/self-signed certificate'),
            'use_upstream_host': _('Send the upstream address as Host'),
            'serve_on_primary': _('Serve on the primary server'),
            'all_workers': _('Serve on all cluster workers'),
            'workers': _('Cluster workers'),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        super().__init__(*args, **kwargs)
        self.fields['display_name'].required = True
        self.cluster_enabled = ClusterSettings.cluster_enabled()

        cluster_rows = []
        if self.cluster_enabled:
            self.fields['workers'].queryset = Worker.objects.order_by('name')
            self.fields['workers'].help_text = _('Select specific workers, or leave empty when serving on all cluster workers.')
            if not self.instance.pk:
                self.initial.setdefault('all_workers', True)
            if not ClusterSettings.primary_serves_clients():
                self.fields['serve_on_primary'].help_text = _(
                    'WireGuard is disabled on the primary server in the cluster settings, so it does not publish '
                    'applications until it is enabled again.'
                )
            cluster_rows = [
                HTML(f'<hr><h5>{_("Cluster")}</h5><p class="text-body-secondary">{_("Servers that publish this application.")}</p>'),
                Div(
                    Div('serve_on_primary', css_class='col-md-12'),
                    Div('all_workers', css_class='col-md-12'),
                    Div('workers', css_class='col-md-12'),
                    css_class='row'
                ),
            ]
        else:
            for field_name in ('serve_on_primary', 'all_workers', 'workers'):
                del self.fields[field_name]

        self.helper = FormHelper()
        self.helper.layout = Layout(
            Div(
                Div('display_name', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div('upstream', css_class='col-md-12'),
                Div('allow_invalid_cert', css_class='col-md-12'),
                Div('use_upstream_host', css_class='col-md-12'),
                css_class='row'
            ),
            *cluster_rows,
            Div(
                Div(
                    Submit('submit', _('Save'), css_class='btn btn-primary'),
                    HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                    css_class='col-md-12'
                ),
                css_class='row'
            )
        )

    def clean(self):
        cleaned_data = super().clean()
        upstream = (cleaned_data.get("upstream") or "").strip()

        if upstream:
            if "wireguard-webadmin:8000" in upstream:
                self.add_error("upstream", _("This upstream is reserved by the system."))

            if " " in upstream:
                self.add_error("upstream", _("Upstream URL cannot contain spaces."))

            parsed = urlparse(upstream)
            is_valid = (parsed.scheme in {"http", "https"} and bool(parsed.netloc))

            if not is_valid:
                self.add_error("upstream", _("Enter a valid upstream URL starting with http:// or https://"))
            elif parsed.path not in ("", "/") or parsed.query or parsed.fragment:
                self.add_error("upstream", _("Upstream must be a bare host address with no path, query or fragment. Use http://host or http://host:port"))
            elif parsed.scheme == "http" and cleaned_data.get("allow_invalid_cert"):
                self.add_error("allow_invalid_cert", _("This option is only available for https:// upstreams."))

        if self.cluster_enabled:
            all_workers = cleaned_data.get('all_workers')
            selected_workers = cleaned_data.get('workers')
            if all_workers and selected_workers:
                self.add_error('workers', _('Leave this empty when the application is served on all cluster workers.'))
            if not cleaned_data.get('serve_on_primary') and not all_workers and not selected_workers:
                self.add_error(None, _('Select at least one server to publish this application.'))
            served_by_workers = all_workers or bool(selected_workers)
            if served_by_workers and self.instance.pk:
                http_hosts = self.instance.hosts.filter(certificate_type='http_challenge').values_list('hostname', flat=True)
                if http_hosts:
                    self.add_error(None, _(
                        'Applications served by cluster workers require DNS validation or self-signed certificates. '
                        'Change the certificate of these hosts first: %(hosts)s'
                    ) % {'hosts': ', '.join(http_hosts)})

        return cleaned_data


class ApplicationHostForm(forms.ModelForm):
    class Meta:
        model = ApplicationHost
        fields = ['hostname', 'certificate_type', 'dns_credential', 'certificate_fallback']
        labels = {
            'hostname': _('Hostname'),
            'certificate_type': _('Certificate'),
            'dns_credential': _('DNS Credential'),
            'certificate_fallback': _('Use a self-signed certificate if the trusted certificate cannot be issued'),
        }

    def clean(self):
        cleaned_data = super().clean()
        hostname = (cleaned_data.get('hostname') or '').strip()
        certificate_type = cleaned_data.get('certificate_type')
        dns_credential = cleaned_data.get('dns_credential')

        if hostname and not self.is_reserved:
            if any(c in hostname for c in ('{', '}', '\n', '\r', '\x00', ' ')):
                self.add_error('hostname', _('Hostname contains invalid characters.'))

            webadmin_hostnames = [host.lower() for host in settings.ALLOWED_HOSTS]
            if hostname.lower() in webadmin_hostnames:
                self.add_error('hostname', _('This hostname is already used by WireGuard WebAdmin.'))

        application = self.instance.application if self.instance.pk else self.application
        if certificate_type == 'http_challenge' and application and application.served_by_workers:
            self.add_error('certificate_type', _(
                'This application is served by cluster workers. Use DNS validation or a self-signed certificate.'
            ))

        if hostname and is_ip_address(hostname) and certificate_type != 'self_signed':
            self.add_error('certificate_type', _('IP addresses can only use a self-signed certificate.'))

        if certificate_type == 'dns_challenge':
            if not dns_credential:
                self.add_error('dns_credential', _('Select a DNS credential to use the DNS validation.'))
            elif hostname and len(dns_credential.delegation_target(hostname) or '') > 253:
                self.add_error('dns_credential', _(
                    'The challenge record of this hostname in the delegation domain exceeds the DNS name limit.'
                ))
        elif dns_credential:
            self.add_error('dns_credential', _('A DNS credential can only be used with the DNS validation.'))

        # The fallback keeps WireGuard WebAdmin reachable when the ACME certificate cannot be issued
        if self.is_reserved or certificate_type == 'self_signed':
            cleaned_data['certificate_fallback'] = True

        return cleaned_data

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        self.is_reserved = kwargs.pop('is_reserved', False)
        self.application = kwargs.pop('application', None)
        super().__init__(*args, **kwargs)
        self.fields['dns_credential'].required = False
        if self.is_reserved:
            self.fields['hostname'].disabled = True
            self.fields['certificate_fallback'].disabled = True

        self.helper = FormHelper()
        self.helper.layout = Layout(
            Div(
                Div('hostname', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div('certificate_type', css_class='col-md-12'),
                Div('dns_credential', css_class='col-md-12'),
                Div(HTML('{% include "app_gateway/dns_delegation_alert.html" %}'), css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div('certificate_fallback', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div(
                    Submit('submit', _('Save'), css_class='btn btn-primary'),
                    HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                    css_class='col-md-12'
                ),
                css_class='row'
            )
        )


class AccessPolicyForm(forms.ModelForm):
    class Meta:
        model = AccessPolicy
        fields = ['display_name', 'policy_type', 'groups', 'methods']
        labels = {
            'display_name': _('Name'),
            'policy_type': _('Policy Type'),
            'groups': _('Allowed Groups'),
            'methods': _('Authentication Methods'),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        policy_type = kwargs.pop('policy_type', None)
        super().__init__(*args, **kwargs)
        self.fields['display_name'].required = True

        if self.instance and self.instance.pk:
            policy_type = self.instance.policy_type

        if policy_type and not self.initial.get('policy_type'):
            self.initial['policy_type'] = policy_type

        self.fields['policy_type'].widget = forms.HiddenInput()

        self.helper = FormHelper()

        if policy_type in ['public', 'deny']:
            self.helper.layout = Layout(
                Div(
                    Div('display_name', css_class='col-md-12'),
                    'policy_type',
                    css_class='row'
                ),
                Div(
                    Div(
                        Submit('submit', _('Save'), css_class='btn btn-primary'),
                        HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                        css_class='col-md-12'
                    ),
                    css_class='row'
                )
            )
        else:
            self.helper.layout = Layout(
                Div(
                    Div('display_name', css_class='col-md-12'),
                    'policy_type',
                    css_class='row'
                ),
                Div(Div('methods', css_class='col-md-12'), css_class='row'),
                Div(Div('groups', css_class='col-md-12'), css_class='row'),
                Div(
                    Div(
                        Submit('submit', _('Save'), css_class='btn btn-primary'),
                        HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                        css_class='col-md-12'
                    ),
                    css_class='row'
                )
            )

    def clean(self):
        cleaned_data = super().clean()
        policy_type = cleaned_data.get('policy_type')
        groups = cleaned_data.get('groups')
        methods = cleaned_data.get('methods')

        if policy_type == 'protected':
            has_local_password = False
            local_password_count = 0
            oidc_count = 0
            totp_count = 0
            email_code_count = 0
            has_groups = groups and len(groups) > 0

            # Count authentication methods
            if methods:
                for method in methods:
                    if method.auth_type == 'local_password':
                        has_local_password = True
                        local_password_count += 1
                    elif method.auth_type == 'oidc':
                        oidc_count += 1
                    elif method.auth_type == 'totp':
                        totp_count += 1
                    elif method.auth_type == 'email_code':
                        email_code_count += 1

            # Rule: Cannot select more than one local password method
            if local_password_count > 1:
                self.add_error('methods', _("Cannot select more than one Local Password authentication method."))

            # Rule: Cannot select more than one oidc method
            if oidc_count > 1:
                self.add_error('methods', _("Cannot select more than one OpenID Connect (OIDC) authentication method."))

            # Rule: Cannot select more than one TOTP method
            if totp_count > 1:
                self.add_error('methods', _("Cannot select more than one TOTP authentication method."))

            # Rule: Cannot select more than one email code method
            if email_code_count > 1:
                self.add_error('methods', _("Cannot select more than one Email Code authentication method."))

            # Rule: Cannot mix email code with another method that identifies the user
            if email_code_count > 0 and (local_password_count > 0 or oidc_count > 0):
                self.add_error('methods', _("Email Code cannot be combined with Local Password or OpenID Connect (OIDC)."))

            # Rule: Cannot mix local password and oidc
            if local_password_count > 0 and oidc_count > 0:
                self.add_error('methods', _("Cannot select both Local Password and OpenID Connect (OIDC) authentication methods."))

            # Rule: If local password is selected, at least one user group must be selected
            if has_local_password and not has_groups:
                self.add_error('groups', _("At least one user group must be selected when using Local Password authentication."))

            # Rule: If local password is NOT selected, user groups cannot be selected
            if not has_local_password and has_groups:
                self.add_error('groups', _("User groups can only be used with Local Password authentication."))

        return cleaned_data


class ApplicationPolicyForm(forms.ModelForm):
    class Meta:
        model = ApplicationPolicy
        fields = ['default_policy']
        labels = {
            'default_policy': _('Default Policy'),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        super().__init__(*args, **kwargs)

        self.helper = FormHelper()
        self.helper.layout = Layout(
            Div(
                Div('default_policy', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div(
                    Submit('submit', _('Save'), css_class='btn btn-primary'),
                    HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                    css_class='col-md-12'
                ),
                css_class='row'
            )
        )


class SecurityPolicyForm(forms.ModelForm):
    UNIT_MINUTES = {'minutes': 1, 'hours': 60, 'days': 1440}
    SCANNER_BLOCK_FIELDS = ('scanner_block_minutes', 'bait_paths')
    MINIMUM_IDLE_TIMEOUT = 10

    session_duration_value = forms.IntegerField(
        label=_('Session duration'), min_value=1,
        help_text=_('Counted from the login. After it a new login is required, even while in use.')
    )
    session_duration_unit = forms.ChoiceField(
        label=_('Unit'), choices=[('hours', _('Hour(s)')), ('days', _('Day(s)'))]
    )
    idle_timeout_value = forms.IntegerField(
        label=_('Idle timeout'), min_value=0,
        help_text=_('Ends the session after this time without use. Minimum of 10 minutes, or 0 to disable.')
    )
    idle_timeout_unit = forms.ChoiceField(
        label=_('Unit'), choices=[('minutes', _('Minute(s)')), ('hours', _('Hour(s)'))]
    )

    class Meta:
        model = SecurityPolicy
        fields = [
            'persistent_session',
            'attempts_per_minute', 'failures_per_hour',
            'challenge_difficulty', 'challenge_progressive',
            'scanner_block_enabled', 'bait_paths', 'scanner_block_minutes', 'exempt_networks',
        ]
        labels = {
            'persistent_session': _('Persistent session cookie'),
            'attempts_per_minute': _('Login rate limit (attempts per minute)'),
            'failures_per_hour': _('Failed attempts per hour, per IP'),
            'challenge_difficulty': _('Proof of work difficulty'),
            'challenge_progressive': _('Double the difficulty after each failed attempt'),
            'scanner_block_enabled': _('Block IPs that request a honeypot path'),
            'scanner_block_minutes': _('Block duration (minutes)'),
            'bait_paths': _('Honeypot paths'),
            'exempt_networks': _('Scanner blocking exempt networks'),
        }
        help_texts = {
            'attempts_per_minute': _('Counts every login attempt, right or wrong.'),
            'failures_per_hour': _('Counts only wrong passwords and codes. Use 0 for no limit.'),
            'persistent_session': _('Keeps the user logged in after closing the browser, until the session ends.'),
            'challenge_difficulty': _('How long the visitor waits, on a recent computer. Phones and older computers can take several times longer.'),
            'challenge_progressive': _('Applies only to the IP that failed, up to the Very high level. It returns to normal after 15 minutes without failures.'),
            'bait_paths': _('One path per line. Each path must start with /. End with * to include everything that starts with it, such as /.env* or /wp-admin/*. Use only paths that do not exist in the application.'),
            'exempt_networks': _('One network per line, in CIDR notation. Applies to all applications. The brute force protection still applies to these networks.'),
        }
        widgets = {
            'bait_paths': forms.Textarea(attrs={'rows': 9}),
            'exempt_networks': forms.Textarea(attrs={'rows': 6}),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        super().__init__(*args, **kwargs)

        self.set_initial_time('session_duration', 'days', 'hours')
        self.set_initial_time('idle_timeout', 'hours', 'minutes')

        self.scanner_block_fields = list(self.SCANNER_BLOCK_FIELDS)
        exempt_networks_rows = []
        if self.instance.application:
            del self.fields['exempt_networks']
        else:
            exempt_networks_class = 'row'
            # The networks stay editable while an application uses them, even with the global blocking disabled
            if not SecurityPolicy.objects.filter(application__isnull=False, scanner_block_enabled=True).exists():
                self.scanner_block_fields.append('exempt_networks')
                exempt_networks_class = 'row scanner-block-group'
            exempt_networks_rows = [Div(Div('exempt_networks', css_class='col-xl-12'), css_class=exempt_networks_class)]

        self.helper = FormHelper()
        self.helper.layout = Layout(
            HTML(f'<h5>{_("Session")}</h5>'),
            Div(
                Div('session_duration_value', css_class='col-xl-8'),
                Div('session_duration_unit', css_class='col-xl-4'),
                css_class='row'
            ),
            Div(
                Div('idle_timeout_value', css_class='col-xl-8'),
                Div('idle_timeout_unit', css_class='col-xl-4'),
                css_class='row'
            ),
            Div(
                Div('persistent_session', css_class='col-xl-12'),
                css_class='row'
            ),
            HTML(
                f'<hr><h5>{_("Brute force protection")}</h5>'
                f'<p class="text-body-secondary">{_("Limits for each IP address. When one is reached, new logins from that IP are refused until the period ends.")}</p>'
            ),
            Div(
                Div('attempts_per_minute', css_class='col-xl-6'),
                Div('failures_per_hour', css_class='col-xl-6'),
                css_class='row'
            ),
            HTML(
                f'<hr><h5>{_("Proof of work (Browser verification)")}</h5>'
                f'<p class="text-body-secondary">{_("Protects the login against bots. Before the login form opens, the visitor's browser has to solve a math problem. It is automatic: the visitor only sees a waiting screen.")}</p>'
            ),
            Div(
                Div('challenge_difficulty', css_class='col-xl-12'),
                css_class='row'
            ),
            Div(
                Div('challenge_progressive', css_class='col-xl-12'),
                css_class='row challenge-progressive-group'
            ),
            HTML(
                f'<hr><h5>{_("Scanner blocking")}</h5>'
                f'<p class="text-body-secondary">{_("Bots scan sites looking for exposed files. An IP that asks for one of the paths below loses access to the whole application for a while.")}</p>'
            ),
            Div(
                Div('scanner_block_enabled', css_class='col-xl-12'),
                css_class='row'
            ),
            Div(
                Div('bait_paths', css_class='col-xl-12'),
                Div('scanner_block_minutes', css_class='col-xl-6'),
                css_class='row scanner-block-group'
            ),
            *exempt_networks_rows,
            Div(
                Div(
                    Submit('submit', _('Save'), css_class='btn btn-primary'),
                    HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                    css_class='col-xl-12'
                ),
                css_class='row'
            )
        )

    def set_initial_time(self, prefix, larger_unit, smaller_unit):
        minutes = getattr(self.instance, f'{prefix}_minutes')
        unit = larger_unit if minutes and minutes % self.UNIT_MINUTES[larger_unit] == 0 else smaller_unit
        self.initial[f'{prefix}_value'] = minutes // self.UNIT_MINUTES[unit]
        self.initial[f'{prefix}_unit'] = unit

    def cleaned_minutes(self, prefix):
        value = self.cleaned_data.get(f'{prefix}_value')
        unit = self.cleaned_data.get(f'{prefix}_unit')
        if value is None or not unit:
            return None
        return value * self.UNIT_MINUTES[unit]

    def keep_saved_values(self, field_names):
        """Fields hidden by a disabled option keep their values, so an error in them cannot block the form."""
        for field_name in field_names:
            self.errors.pop(field_name, None)
            self.cleaned_data[field_name] = getattr(self.instance, field_name)

    def is_valid_bait_path(self, bait_path):
        """A path starting with /, with an optional * at the end to include everything that starts with it."""
        return bool(re.fullmatch(r'/[^\s?#*]*\*?', bait_path))

    def clean(self):
        cleaned_data = super().clean()

        session_duration = self.cleaned_minutes('session_duration')
        if session_duration:
            self.instance.session_duration_minutes = session_duration

        idle_timeout = self.cleaned_minutes('idle_timeout')
        if idle_timeout is not None:
            self.instance.idle_timeout_minutes = idle_timeout
        if idle_timeout:
            if idle_timeout < self.MINIMUM_IDLE_TIMEOUT:
                self.add_error('idle_timeout_value', _('Use at least 10 minutes, or 0 to disable.'))
            elif session_duration and idle_timeout >= session_duration:
                self.add_error('idle_timeout_value', _('The idle timeout must be shorter than the session duration.'))

        if cleaned_data.get('scanner_block_enabled'):
            bait_paths = []
            for bait_path in (cleaned_data.get('bait_paths') or '').splitlines():
                bait_path = bait_path.strip()
                if not bait_path or bait_path in bait_paths:
                    continue
                if not self.is_valid_bait_path(bait_path):
                    self.add_error('bait_paths', _('Invalid path: %(path)s') % {'path': bait_path})
                bait_paths.append(bait_path)
            if not bait_paths:
                self.add_error('bait_paths', _('Enter at least one path.'))
            if 'bait_paths' not in self.errors:
                cleaned_data['bait_paths'] = '\n'.join(bait_paths)
        else:
            self.keep_saved_values(self.scanner_block_fields)

        if 'exempt_networks' in self.fields:
            exempt_networks = []
            for exempt_network in (cleaned_data.get('exempt_networks') or '').split():
                try:
                    exempt_network = str(ipaddress.ip_network(exempt_network, strict=False))
                except ValueError:
                    self.add_error('exempt_networks', _('Invalid network: %(network)s') % {'network': exempt_network})
                    continue
                if exempt_network not in exempt_networks:
                    exempt_networks.append(exempt_network)
            if 'exempt_networks' not in self.errors:
                cleaned_data['exempt_networks'] = '\n'.join(exempt_networks)

        return cleaned_data


class ApplicationRouteForm(forms.ModelForm):
    class Meta:
        model = ApplicationRoute
        fields = ['display_name', 'path_prefix', 'policy', 'order']
        labels = {
            'display_name': _('Route Name'),
            'path_prefix': _('Path Prefix'),
            'policy': _('Policy'),
            'order': _('Order'),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        super().__init__(*args, **kwargs)
        self.fields['display_name'].required = True

        self.helper = FormHelper()
        self.helper.layout = Layout(
            Div(
                Div('display_name', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div('path_prefix', css_class='col-xl-7'),
                Div('order', css_class='col-xl-5'),
                css_class='row'
            ),
            Div(
                Div('policy', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div(
                    Submit('submit', _('Save'), css_class='btn btn-primary'),
                    HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                    css_class='col-md-12'
                ),
                css_class='row'
            )
        )

    # Reserved path prefixes that map to internal system routes
    _RESERVED_PREFIXES = ('/auth-gateway',)

    def clean(self):
        cleaned_data = super().clean()
        path_prefix = (cleaned_data.get('path_prefix') or '').strip()
        if path_prefix:
            if not path_prefix.startswith('/'):
                self.add_error('path_prefix', _('Path prefix must start with /.'))
            elif ' ' in path_prefix:
                self.add_error('path_prefix', _('Path prefix cannot contain spaces.'))
            elif any(c in path_prefix for c in ('{', '}', '\n', '\r', '\x00', '%')):
                self.add_error('path_prefix', _('Path prefix contains invalid characters.'))
            elif any(
                path_prefix == r or path_prefix.startswith(r + '/')
                for r in self._RESERVED_PREFIXES
            ):
                self.add_error('path_prefix', _('This path prefix is reserved by the system.'))
            else:
                cleaned_data['path_prefix'] = path_prefix
        return cleaned_data


class DnsChallengeCredentialForm(forms.ModelForm):
    class Meta:
        model = DnsChallengeCredential
        fields = ['display_name', 'provider', 'delegation_domain']
        labels = {
            'display_name': _('Name'),
            'provider': _('Provider'),
            'delegation_domain': _('Delegation domain'),
        }
        help_texts = {
            'delegation_domain': _(
                'Optional. Zone managed by this credential that receives the challenge records of other domains, '
                'e.g. acme.example.net. Each host then needs a CNAME record pointing to this zone.'
            ),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        super().__init__(*args, **kwargs)
        self.fields['display_name'].required = True

        stored_credentials = self.instance.credentials if self.instance and self.instance.pk else {}
        provider_rows = []
        for provider, provider_data in DNS_PROVIDERS.items():
            provider_fields = []
            for provider_field in provider_data['fields']:
                field_name = self.credential_field_name(provider, provider_field['name'])
                stored_value = stored_credentials.get(provider_field['name'], '') if self.instance.provider == provider else ''
                if provider_field.get('secret'):
                    help_text = ''
                    if stored_value:
                        help_text = _('Leave blank to keep the current value (ending in %(suffix)s).') % {
                            'suffix': stored_value[-4:]
                        }
                    self.fields[field_name] = forms.CharField(
                        label=provider_field['label'], required=False, help_text=help_text,
                        widget=forms.PasswordInput(render_value=False),
                    )
                else:
                    self.fields[field_name] = forms.CharField(
                        label=provider_field['label'], required=False, initial=stored_value,
                    )
                provider_fields.append(Div(field_name, css_class='col-md-12'))
            provider_rows.append(Div(*provider_fields, css_class=f'row provider-group provider-{provider}'))

        self.helper = FormHelper()
        self.helper.layout = Layout(
            Div(
                Div('display_name', css_class='col-xl-6'),
                Div('provider', css_class='col-xl-6'),
                css_class='row'
            ),
            *provider_rows,
            Div(
                Div('delegation_domain', css_class='col-md-12'),
                css_class='row'
            ),
            Div(
                Div(
                    Submit('submit', _('Save'), css_class='btn btn-primary'),
                    HTML(f'<a href="{cancel_url}" class="btn btn-outline-secondary">{_("Cancel")}</a>'),
                    css_class='col-md-12'
                ),
                css_class='row'
            )
        )

    @staticmethod
    def credential_field_name(provider, field_name):
        return f'{provider}_{field_name}'

    def clean_delegation_domain(self):
        delegation_domain = (self.cleaned_data.get('delegation_domain') or '').strip().lower().rstrip('.')
        if delegation_domain and not DOMAIN_PATTERN.match(delegation_domain):
            raise forms.ValidationError(_('Enter a valid domain, e.g. acme.example.net'))
        if delegation_domain and self.instance.pk:
            too_long = [
                host.hostname for host in self.instance.hosts.all()
                if len(f'{acme_challenge_base(host.hostname)}.{delegation_domain}') > 253
            ]
            if too_long:
                raise forms.ValidationError(_(
                    'The challenge record of these hosts would exceed the DNS name limit: %(hosts)s'
                ) % {'hosts': ', '.join(too_long)})
        return delegation_domain

    def clean(self):
        cleaned_data = super().clean()
        provider = cleaned_data.get('provider')
        if provider not in DNS_PROVIDERS:
            return cleaned_data

        stored_credentials = {}
        if self.instance and self.instance.pk and self.instance.provider == provider:
            stored_credentials = self.instance.credentials

        credentials = {}
        for provider_field in DNS_PROVIDERS[provider]['fields']:
            field_name = self.credential_field_name(provider, provider_field['name'])
            value = (cleaned_data.get(field_name) or '').strip()
            if not value and provider_field.get('secret'):
                value = stored_credentials.get(provider_field['name'], '')
            if not value:
                self.add_error(field_name, _('This field is required.'))
            elif any(c in value for c in ('\n', '\r', '\x00')):
                self.add_error(field_name, _('This field contains invalid characters.'))
            elif provider_field.get('pattern') and not re.match(provider_field['pattern'], value):
                self.add_error(field_name, _('The value does not match the expected format for this provider.'))
            credentials[provider_field['name']] = value

        self.instance.credentials = credentials
        return cleaned_data
