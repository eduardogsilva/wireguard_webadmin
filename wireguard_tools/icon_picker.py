from crispy_forms.layout import Field
from django import forms
from django.utils.translation import gettext_lazy as _

from wireguard_tools.icons import ICON_CHOICES, ICON_GROUPS


class IconPickerWidget(forms.RadioSelect):
    class Media:
        css = {'all': ('icon-picker.css',)}
        js = ('icon-picker.js',)


class IconField(forms.ChoiceField):
    """Optional icon, shown with IconPicker in the form layout. Empty means the automatic icon."""
    widget = IconPickerWidget
    icon_groups = ICON_GROUPS

    def __init__(self, *, automatic_icon='device-desktop', **kwargs):
        self.automatic_icon = automatic_icon
        super().__init__(**{'label': _('Icon'), 'choices': ICON_CHOICES, 'required': False, **kwargs})


class IconPicker(Field):
    template = 'template_parts/icon_picker.html'
