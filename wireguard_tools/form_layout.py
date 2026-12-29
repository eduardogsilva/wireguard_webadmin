from crispy_forms.layout import HTML
from django.utils.html import format_html


def section_title(title):
    """Title of a group of fields, used in crispy layouts."""
    return HTML(format_html('<h2 class="h6 border-bottom pb-2 mt-4 mb-3">{}</h2>', title))
