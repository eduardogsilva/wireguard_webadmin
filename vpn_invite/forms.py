from crispy_bootstrap5.bootstrap5 import Switch
from crispy_forms.bootstrap import Tab, TabHolder
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, HTML, Layout, Submit
from django import forms
from django.urls import reverse_lazy
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import InviteSettings

DOWNLOAD_BUTTON_COUNT = 5


def _section_title(title):
    return HTML(format_html('<h2 class="h6 border-bottom pb-2 mt-4 mb-3">{}</h2>', title))


class InviteSettingsForm(forms.ModelForm):
    class Meta:
        model = InviteSettings
        fields = [
            'default_password',
            'enforce_random_password',
            'required_user_level',
            'random_password_length',
            'random_password_complexity',
            'invite_expiration',
            'download_1_label',
            'download_2_label',
            'download_3_label',
            'download_4_label',
            'download_5_label',
            'download_1_url',
            'download_2_url',
            'download_3_url',
            'download_4_url',
            'download_5_url',
            'download_1_enabled',
            'download_2_enabled',
            'download_3_enabled',
            'download_4_enabled',
            'download_5_enabled',
            'download_instructions',
            'invite_url',
            'invite_text_body',
            'invite_email_subject',
            'invite_email_body',
            'invite_email_enabled',
            'invite_whatsapp_body',
            'invite_whatsapp_enabled',
        ]

    class Media:
        js = ('invite-settings.js',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['invite_url'].label = _('Invite URL')
        self.fields['invite_url'].help_text = _('Public address that opens the invites. It must end with /invite/.')
        self.fields['required_user_level'].label = _('Required User Level')
        self.fields['required_user_level'].help_text = _('Lowest user level that can create invites.')
        self.fields['invite_expiration'].label = _('Expiration (minutes)')
        self.fields['invite_expiration'].widget.attrs.update({'min': 1, 'max': 1440})
        self.fields['enforce_random_password'].label = _('Random Password')
        self.fields['enforce_random_password'].help_text = _(
            'Create a different password for each invite. When disabled, every invite uses the default password.'
        )
        self.fields['default_password'].label = _('Default Password')
        self.fields['default_password'].help_text = _('At least 6 characters.')
        self.fields['random_password_length'].label = _('Random Password Length')
        self.fields['random_password_complexity'].label = _('Random Password Complexity')
        self.fields['download_instructions'].label = _('Web Page Instructions')
        self.fields['invite_email_enabled'].label = _('Email Enabled')
        self.fields['invite_email_subject'].label = _('Email Subject')
        self.fields['invite_email_body'].label = _('Email Message')
        self.fields['invite_whatsapp_enabled'].label = _('WhatsApp Enabled')
        self.fields['invite_whatsapp_body'].label = _('WhatsApp Message')
        self.fields['invite_text_body'].label = _('Text Message')
        self.fields['download_instructions'].widget.attrs['rows'] = 5
        for field_name in ('invite_email_body', 'invite_whatsapp_body', 'invite_text_body'):
            self.fields.get(field_name).widget.attrs['rows'] = 9

        # The labels are shown once, above the list of buttons
        download_rows = []
        for number in range(1, DOWNLOAD_BUTTON_COUNT + 1):
            for field_suffix, label in (('label', _('Text')), ('url', _('URL')), ('enabled', _('Enabled'))):
                field = self.fields.get(f'download_{number}_{field_suffix}')
                field.label = ''
                field.widget.attrs.update({'aria-label': f'{label} {number}', 'placeholder': label})
            download_rows.append(Div(
                Div(Switch(f'download_{number}_enabled'), css_class='col-auto'),
                Div(f'download_{number}_label', css_class='col-9 col-md-3'),
                Div(f'download_{number}_url', css_class='col-12 col-md'),
                css_class='row g-2 align-items-start invite-download',
            ))

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            TabHolder(
                Tab(
                    _('General Settings'),
                    Div(
                        Div('invite_url', css_class='col-12'),
                        Div('required_user_level', css_class='col-md-6'),
                        Div('invite_expiration', css_class='col-md-6'),
                        css_class='row',
                    ),
                    _section_title(_('Password')),
                    Switch('enforce_random_password'),
                    Div(
                        Div('random_password_length', css_class='col-md-6'),
                        Div('random_password_complexity', css_class='col-md-6'),
                        css_class='row', data_random_password='true',
                    ),
                    Div(
                        Div('default_password', css_class='col-md-6'),
                        css_class='row', data_random_password='false',
                    ),
                    css_id='invite-general',
                ),
                Tab(
                    _('Invite page'),
                    'download_instructions',
                    _section_title(_('Download Buttons')),
                    *download_rows,
                    css_id='invite-page',
                ),
                Tab(
                    _('Message templates'),
                    HTML(format_html('<p class="text-body-secondary">{}</p>', format_html(
                        _('Use {} where the invite link goes. It is required. Use {} for the number of minutes until it '
                          'expires.'),
                        format_html('<code>{}</code>', '{invite_url}'),
                        format_html('<code>{}</code>', '{expire_minutes}'),
                    ))),
                    _section_title(_('Email')),
                    Switch('invite_email_enabled'),
                    'invite_email_subject',
                    'invite_email_body',
                    _section_title(_('WhatsApp')),
                    Switch('invite_whatsapp_enabled'),
                    'invite_whatsapp_body',
                    _section_title(_('Text')),
                    'invite_text_body',
                    css_id='invite-messages',
                ),
            ),
            Submit('submit', _('Save')),
            HTML(format_html(
                ' <a class="btn btn-outline-secondary" href="{}">{}</a>', reverse_lazy('vpn_invite_list'), _('Back')
            )),
        )

    def clean(self):
        cleaned_data = super().clean()

        # Validate invite_url: it must start with 'https://' and end with '/invite/'
        invite_url = cleaned_data.get('invite_url')
        if invite_url:
            if not invite_url.startswith("https://"):
                self.add_error('invite_url', _("Invite URL must start with %(prefix)s.") % {'prefix': "'https://'"})
            if not invite_url.endswith("/invite/"):
                self.add_error('invite_url', _("Invite URL must end with '/invite/'."))

        # Validate invite_expiration: must be between 1 and 1440 minutes
        invite_expiration = cleaned_data.get('invite_expiration')
        if invite_expiration is not None:
            if invite_expiration < 1 or invite_expiration > 1440:
                self.add_error('invite_expiration', _("Expiration (minutes) must be between 1 and 1440."))

        # Validate default_password based on enforce_random_password flag
        default_password = cleaned_data.get('default_password') or ''
        enforce_random_password = cleaned_data.get('enforce_random_password')
        random_password_length = cleaned_data.get('random_password_length')
        if enforce_random_password is True:
            # Not used, and hidden in the form
            default_password = cleaned_data['default_password'] = ''
            if random_password_length is not None and random_password_length < 6:
                self.add_error('random_password_length', _("Random password length must be at least 6 characters."))
        else:
            # When random password is disabled, default password must be provided and have at least 6 characters.
            if not default_password:
                self.add_error('default_password',
                               _("Default password must be provided when random password is disabled."))
            elif len(default_password) < 6:
                self.add_error('default_password', _("Default password must be at least 6 characters long."))

        # Validate download buttons: if enabled, the respective text and url fields must not be blank.
        for i in range(1, DOWNLOAD_BUTTON_COUNT + 1):
            enabled = cleaned_data.get(f'download_{i}_enabled')
            label = (cleaned_data.get(f'download_{i}_label') or '').strip()
            url = (cleaned_data.get(f'download_{i}_url') or '').strip()
            if enabled:
                if not label:
                    self.add_error(f'download_{i}_label',
                                   _("Text field must not be empty when download button is enabled."))
                if not url:
                    self.add_error(f'download_{i}_url', _("URL field must not be empty when download button is enabled."))

        # Validate that default_password is not contained in any message templates or the subject
        message_fields = ['invite_text_body', 'invite_email_subject', 'invite_email_body', 'invite_whatsapp_body']
        if default_password:
            for field in message_fields:
                content = cleaned_data.get(field) or ''
                if default_password in content:
                    self.add_error('default_password',
                                   _("Default password must not be contained in any message template. Found at: ") + f"{field.replace('_', ' ')}.")

        # Validate that all message templates include the placeholder '{invite_url}'
        for field in message_fields:
            if field != 'invite_email_subject':
                content = cleaned_data.get(field) or ''
                if '{invite_url}' not in content:
                    self.add_error(field, _("The template must include the placeholder '{invite_url}'."))

        return cleaned_data
