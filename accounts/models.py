import uuid

from django.db import models


class UsedLoginChallenge(models.Model):
    """Challenge already solved by a login form, kept until it expires because each solution is accepted only once."""
    challenge = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return self.challenge
