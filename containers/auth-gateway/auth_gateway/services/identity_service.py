from auth_gateway.models.auth import EmailMethodModel, OIDCMethodModel


def is_email_allowed(method: EmailMethodModel, email: str | None) -> bool:
    """
    Check an email verified by the method against its allowed emails and domains. Empty lists refuse everyone, unless
    the method allows any account. The entries of the email itself take precedence over its domain, so one address of
    an allowed domain can be disabled or expire. A domain does not include its subdomains.
    """
    if isinstance(method, OIDCMethodModel) and method.allow_any_account:
        return True
    if not email:
        return False
    normalized_email = email.lower()
    domain = normalized_email.rpartition("@")[2]
    entries = [item for item in method.allowed_emails if item.value.lower() == normalized_email]
    if not entries:
        entries = [item for item in method.allowed_domains if item.value.lower() == domain]
    return any(entry.is_available() for entry in entries)
