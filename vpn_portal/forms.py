import ipaddress

from crispy_bootstrap5.bootstrap5 import Switch
from crispy_forms.bootstrap import PrependedText, Tab, TabHolder
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, HTML, Layout, Submit
from django import forms
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from gatekeeper.forms import add_auth_method_errors
from gatekeeper.models import AuthMethod, IDENTITY_AUTH_TYPES
from routing_templates.models import RoutingTemplate
from vpn_portal.models import VpnProfile
from wireguard_tools.form_layout import section_title
from wireguard_tools.icon_picker import IconField, IconPicker


class RoutingTemplateChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f'{obj.wireguard_instance} - {obj.name}'


class VpnProfileForm(forms.ModelForm):
    routing_template = RoutingTemplateChoiceField(
        label=_('Routing Template'),
        queryset=RoutingTemplate.objects.select_related('wireguard_instance').order_by(
            'wireguard_instance__instance_id', 'name'
        ),
        required=False,
        help_text=_('Leave empty to use the default template of the instance.'),
    )
    icon = IconField(label=_('Peer icon'), help_text=_('Used for all peers of this profile, including existing ones.'))

    class Media:
        js = ('form-tabs.js', 'vpn-profile-form.js')

    class Meta:
        model = VpnProfile
        fields = [
            'name', 'slug', 'active', 'wireguard_instance', 'methods', 'groups', 'session_duration',
            'schedule_profile', 'valid_from', 'valid_to', 'suspend_mode', 'address_pool', 'routing_template',
            'speed_profile', 'peer_group', 'device_limit', 'approve_first_device', 'allow_device_requests',
            'show_config_once', 'prevent_device_removal', 'remove_unused_after', 'icon', 'instructions',
        ]
        labels = {
            'name': _('Name'),
            'slug': _('Page address'),
            'active': _('Active'),
            'wireguard_instance': _('WireGuard Instance'),
            'methods': _('Authentication Methods'),
            'groups': _('Allowed Groups'),
            'session_duration': _('Session duration (hours)'),
            'schedule_profile': _('Schedule Profile'),
            'valid_from': _('Valid from'),
            'valid_to': _('Valid to'),
            'suspend_mode': _('When the session ends'),
            'address_pool': _('Reserved network'),
            'speed_profile': _('Speed Profile'),
            'peer_group': _('Peer Group'),
            'device_limit': _('Devices per account'),
            'approve_first_device': _('Require approval for the first device'),
            'allow_device_requests': _('Allow requests for more devices'),
            'show_config_once': _('Show the configuration only once'),
            'prevent_device_removal': _('Prevent users from removing their devices'),
            'remove_unused_after': _('Remove unused devices after (days)'),
            'instructions': _('Instructions'),
        }
        help_texts = {
            'slug': _('Users open this profile at /portal/&lt;address&gt;/ on the same host as this panel.'),
            'groups': _('Required for Local Password. Not used by the other methods.'),
            'active': _('Disabling the profile ends its active sessions.'),
            'session_duration': _('Counted from the time the user signs in.'),
            'suspend_mode': _(
                'Deleting the peer also deletes its traffic history. Suspend it to keep the history between sessions.'
            ),
            'prevent_device_removal': _(
                'Removing a device deletes its traffic history. Administrators can still remove devices, and unused '
                'devices are still removed after the time set above.'
            ),
            'address_pool': _(
                'Range within the instance network, such as 10.0.0.128/26. Leave empty to use any available address.'
            ),
            'speed_profile': _('Leave empty to use the default profile of the instance.'),
            'device_limit': _('Use 0 for no limit.'),
            'remove_unused_after': _('Counted from the end of the last session. Leave empty to never remove them.'),
            'instructions': _('Shown to users after they sign in.'),
        }
        widgets = {
            'methods': forms.CheckboxSelectMultiple(),
            'groups': forms.CheckboxSelectMultiple(),
            'suspend_mode': forms.RadioSelect(),
            'valid_from': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'valid_to': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'instructions': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        cancel_url = kwargs.pop('cancel_url', '#')
        super().__init__(*args, **kwargs)
        self.fields['methods'].queryset = AuthMethod.objects.exclude(auth_type='ip_address')
        if self.instance.pk and self.instance.devices.exists():
            self.fields['wireguard_instance'].disabled = True
            self.fields['wireguard_instance'].help_text = _(
                'The instance cannot be changed while the profile has devices.'
            )

        local_password_methods = self.fields['methods'].queryset.filter(auth_type='local_password')

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            TabHolder(
                Tab(
                    _('Profile'),
                    Switch('active'),
                    Div(
                        Div('name', css_class='col-md-6'),
                        Div('wireguard_instance', css_class='col-md-6'),
                        Div(PrependedText('slug', '/portal/'), css_class='col-12'),
                        css_class='row',
                    ),
                    section_title(_('Authentication')),
                    'methods',
                    Div(
                        'groups',
                        data_local_password_methods=' '.join(str(method.pk) for method in local_password_methods),
                    ),
                    'instructions',
                    css_id='vpn-profile-general',
                ),
                Tab(
                    _('Session'),
                    Div(
                        Div('session_duration', css_class='col-md-6'),
                        Div('schedule_profile', css_class='col-md-6'),
                        Div('valid_from', css_class='col-md-6'),
                        Div('valid_to', css_class='col-md-6'),
                        css_class='row',
                    ),
                    'suspend_mode',
                    css_id='vpn-profile-session',
                ),
                Tab(
                    _('Network'),
                    Div(
                        Div('address_pool', css_class='col-12'),
                        Div('routing_template', css_class='col-md-6'),
                        Div('speed_profile', css_class='col-md-6'),
                        Div('peer_group', css_class='col-md-6'),
                        css_class='row',
                    ),
                    css_id='vpn-profile-network',
                ),
                Tab(
                    _('Devices'),
                    'device_limit',
                    'remove_unused_after',
                    Switch('approve_first_device'),
                    Switch('allow_device_requests'),
                    Switch('show_config_once'),
                    Switch('prevent_device_removal'),
                    IconPicker('icon'),
                    css_id='vpn-profile-devices',
                ),
            ),
            Div(
                Submit('submit', _('Save')),
                HTML(format_html('<a href="{}" class="btn btn-outline-secondary">{}</a>', cancel_url, _('Back'))),
            ),
        )

    def clean(self):
        cleaned_data = super().clean()
        wireguard_instance = cleaned_data.get('wireguard_instance')
        routing_template = cleaned_data.get('routing_template')
        valid_from = cleaned_data.get('valid_from')
        valid_to = cleaned_data.get('valid_to')
        methods = cleaned_data.get('methods')

        if methods is not None:
            add_auth_method_errors(self, methods, cleaned_data.get('groups'))
            if not any(method.auth_type in IDENTITY_AUTH_TYPES for method in methods):
                self.add_error('methods', _('Select Local Password, OpenID Connect (OIDC) or Email Code.'))
        if wireguard_instance and routing_template and routing_template.wireguard_instance != wireguard_instance:
            self.add_error('routing_template', _('The routing template belongs to another instance.'))
        if valid_from and valid_to and valid_to <= valid_from:
            self.add_error('valid_to', _('The end date must be after the start date.'))

        address_pool = (cleaned_data.get('address_pool') or '').strip()
        if address_pool and wireguard_instance:
            try:
                pool_network = ipaddress.IPv4Network(address_pool)
            except ValueError:
                self.add_error('address_pool', _('Enter a network address in CIDR notation, such as 10.0.0.128/26.'))
                return cleaned_data
            cleaned_data['address_pool'] = str(pool_network)
            instance_network = wireguard_instance.ip_network
            if not instance_network or not pool_network.subnet_of(instance_network):
                self.add_error('address_pool', _('The network must be inside the instance network (%(network)s).') % {
                    'network': instance_network
                })
                return cleaned_data
            other_profiles = VpnProfile.objects.filter(wireguard_instance=wireguard_instance).exclude(
                address_pool=''
            ).exclude(pk=self.instance.pk)
            for other_profile in other_profiles:
                if pool_network.overlaps(ipaddress.IPv4Network(other_profile.address_pool)):
                    self.add_error('address_pool', _(
                        'The network overlaps the reserved network of the profile "%(name)s".'
                    ) % {'name': other_profile.name})
        return cleaned_data


class PortalDeviceForm(forms.Form):
    """Device added by the user of the portal. The name is written to configuration files, so symbols are refused."""
    name = forms.RegexField(
        label=_('Device name'), regex=r'^[\w .()-]+\Z', max_length=64,
        error_messages={'invalid': _('Use only letters, numbers, spaces, dots, hyphens and parentheses.')},
    )


class PortalPasswordForm(forms.Form):
    username = forms.CharField(max_length=64)
    password = forms.CharField(strip=False)


class PortalEmailForm(forms.Form):
    email = forms.EmailField(max_length=254)

    def clean_email(self):
        return self.cleaned_data['email'].lower()


class PortalCodeForm(forms.Form):
    code = forms.CharField(max_length=32)
