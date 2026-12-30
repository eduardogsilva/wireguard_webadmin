from django import template

from accounts.challenge import challenge_is_disabled

register = template.Library()
register.simple_tag(challenge_is_disabled, name='login_challenge_disabled')
