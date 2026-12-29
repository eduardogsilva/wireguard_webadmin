from crispy_forms.helper import FormHelper
from crispy_forms.layout import Column, Layout, Row, Submit
from django import forms
from django.utils.translation import gettext_lazy as _

from wireguard_tools.models import EmailSettings


class EmailSettingsForm(forms.ModelForm):
    class Meta:
        model = EmailSettings
        fields = [
            'smtp_username',
            'smtp_password',
            'smtp_host',
            'smtp_port',
            'smtp_encryption',
            'smtp_from_address',
            'enabled',
        ]

    def __init__(self, *args, **kwargs):
        super(EmailSettingsForm, self).__init__(*args, **kwargs)

        # Set custom labels for form fields
        self.fields['smtp_username'].label = _('Username')
        self.fields['smtp_password'].label = _('Password')
        self.fields['smtp_host'].label = _('Host')
        self.fields['smtp_port'].label = _('Port')
        self.fields['smtp_encryption'].label = _('Encryption')
        self.fields['smtp_from_address'].label = _('From Address')

        self.fields['smtp_password'].required = True
        self.fields['smtp_host'].required = True
        self.fields['smtp_port'].required = True
        self.fields['smtp_encryption'].required = True
        self.fields['smtp_from_address'].required = True
        self.fields['smtp_username'].required = True
        self.fields['enabled'].label = _('Enabled')

        # Use PasswordInput widget to hide the password
        self.fields['smtp_password'].widget = forms.PasswordInput(render_value=False)

        # Ensure that during edit the saved password is not displayed
        if self.instance and self.instance.pk:
            self.fields['smtp_password'].initial = ''

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('smtp_username', css_class='col-md-4 mb-0'),
                Column('smtp_password', css_class='col-md-4 mb-0'),
                Column('smtp_from_address', css_class='col-md-4 mb-0'),
            ),
            Row(
                Column('smtp_host', css_class='col-md-4 mb-0'),
                Column('smtp_port', css_class='col-md-4 mb-0'),
                Column('smtp_encryption', css_class='col-md-4 mb-0'),
            ),
            Row(
                Column('enabled', css_class='col-md-4 mb-0'),
            ),
            Row(
                Column(
                    Submit('submit', _('Save')),
                    css_class='col-md-12'
                ),
            )
        )

    def clean(self):
        cleaned_data = super().clean()
        smtp_port = cleaned_data.get('smtp_port')
        if smtp_port is not None and smtp_port <= 0:
            self.add_error('smtp_port', _("SMTP port must be between 1 and 65535."))

        return cleaned_data
