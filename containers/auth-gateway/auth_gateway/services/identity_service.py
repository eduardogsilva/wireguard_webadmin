from auth_gateway.models.auth import OIDCMethodModel


def is_email_allowed(method: OIDCMethodModel, email: str | None) -> bool:
    """
    Check an email verified by the method against its allowed emails and domains. Empty lists refuse everyone, unless
    the method allows any account. A domain does not include its subdomains.
    """
    if method.allow_any_account:
        return True
    if not email:
        return False
    normalized_email = email.lower()
    domain = normalized_email.rpartition("@")[2]
    return (
        normalized_email in {item.lower() for item in method.allowed_emails}
        or domain in {item.lower() for item in method.allowed_domains}
    )
