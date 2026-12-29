import hashlib
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

from auth_gateway.models.auth import EmailMethodModel, UserModel
from auth_gateway.models.runtime import RuntimeConfig
from auth_gateway.models.session import OIDCStateRecord, SessionRecord
from auth_gateway.services.identity_service import is_email_allowed
from auth_gateway.services.resolver import resolve_application, resolve_security
from auth_gateway.storage.sqlite import SQLiteStorage

# The last access is written at most this often, so requests do not write to the database
LAST_SEEN_WRITE_INTERVAL = timedelta(minutes=5)
# Factors that verify the email of the user
EMAIL_FACTORS = ("oidc", "email_code")


def session_id_hash(session_id: str) -> str:
    """Identifies a session outside the gateway (snapshot, revocation) without exposing the session ID."""
    return hashlib.sha256(session_id.encode()).hexdigest()


def credential_fingerprint(user: UserModel) -> str:
    """Changes when the password or the TOTP secret of the user changes."""
    value = f"{user.password_hash or ''}\0{user.totp_secret or ''}"
    return hashlib.sha256(value.encode()).hexdigest()[:32]


def session_is_idle(session: SessionRecord, runtime_config: RuntimeConfig) -> bool:
    """True when the session was unused for longer than its application allows."""
    application = resolve_application(runtime_config, session.metadata.get("host", ""))
    if not application:
        return False
    idle_timeout_minutes = resolve_security(runtime_config, application.id).idle_timeout_minutes
    if not idle_timeout_minutes:
        return False
    last_seen = session.metadata.get("last_seen")
    last_use = datetime.fromisoformat(last_seen) if last_seen else session.created_at
    return datetime.now(UTC) - last_use > timedelta(minutes=idle_timeout_minutes)


def session_email_is_allowed(session: SessionRecord, factor: str, runtime_config: RuntimeConfig) -> bool:
    """True while a method used in the login still exists and still allows the email of the session."""
    for method_name in session.metadata.get("factor_methods", {}).get(factor, []):
        method = runtime_config.auth_methods.get(method_name)
        if isinstance(method, EmailMethodModel) and is_email_allowed(method, session.email):
            return True
    return False


def session_is_valid(session: SessionRecord, runtime_config: RuntimeConfig) -> bool:
    """
    A session ends when it is revoked, when it is idle for too long, when the credentials of its user change or the
    user is removed, disabled or outside its dates, or when its email is no longer allowed.
    """
    if session_id_hash(session.session_id) in runtime_config.revoked_sessions:
        return False
    if session.username:
        user = runtime_config.users.get(session.username)
        if not user or not user.is_available() or session.metadata.get("credential") != credential_fingerprint(user):
            return False
    for factor in EMAIL_FACTORS:
        if factor in session.auth_factors and not session_email_is_allowed(session, factor, runtime_config):
            return False
    return not session_is_idle(session, runtime_config)


class SessionService:
    def __init__(self, storage: SQLiteStorage, default_session_minutes: int, oidc_state_ttl_minutes: int):
        self.storage = storage
        self.default_session_minutes = default_session_minutes
        self.oidc_state_ttl_minutes = oidc_state_ttl_minutes

    def get_session(self, session_id: str | None) -> SessionRecord | None:
        if not session_id:
            return None
        session = self.storage.get_session(session_id)
        if not session:
            return None
        if session.expires_at <= datetime.now(UTC):
            self.storage.delete_session(session_id)
            return None
        return session

    def issue_session(
        self,
        existing_session: SessionRecord | None = None,
        *,
        username: str | None = None,
        email: str | None = None,
        subject: str | None = None,
        groups: list[str] | None = None,
        add_factors: list[str] | None = None,
        metadata: dict | None = None,
        expires_in_minutes: int | None = None,
    ) -> SessionRecord:
        now = datetime.now(UTC)
        session = existing_session or SessionRecord(
            session_id=token_urlsafe(32),
            created_at=now,
            updated_at=now,
            expires_at=now + timedelta(minutes=expires_in_minutes or self.default_session_minutes),
        )
        if username is not None:
            session.username = username
        if email is not None:
            session.email = email
        if subject is not None:
            session.subject = subject
        if groups is not None:
            session.groups = groups
        if metadata:
            session.metadata.update(metadata)
        if add_factors:
            was_unauthenticated = not session.auth_factors
            merged_factors = set(session.auth_factors)
            merged_factors.update(add_factors)
            session.auth_factors = sorted(merged_factors)
            # Prevent session fixation: regenerate session ID on first authentication
            if was_unauthenticated and existing_session:
                self.storage.delete_session(existing_session.session_id)
                session.session_id = token_urlsafe(32)
        requested_expiry = now + timedelta(minutes=expires_in_minutes or self.default_session_minutes)
        session.expires_at = min(session.expires_at, requested_expiry) if existing_session else requested_expiry
        session.updated_at = now
        self.storage.save_session(session)
        return session

    def touch(self, session: SessionRecord, idle_timeout_minutes: int = 0) -> None:
        """
        Record the last access, at most once per LAST_SEEN_WRITE_INTERVAL. Short idle timeouts are recorded more
        often, otherwise the session could end too early.
        """
        write_interval = LAST_SEEN_WRITE_INTERVAL
        if idle_timeout_minutes:
            write_interval = min(write_interval, timedelta(minutes=idle_timeout_minutes) / 10)
        now = datetime.now(UTC)
        last_seen = session.metadata.get("last_seen")
        if last_seen and now - datetime.fromisoformat(last_seen) < write_interval:
            return
        session.metadata["last_seen"] = now.isoformat()
        self.storage.save_session(session)

    def delete_session(self, session_id: str | None) -> None:
        if session_id:
            self.storage.delete_session(session_id)

    def create_oidc_state(self, method_name: str, host: str, next_url: str) -> OIDCStateRecord:
        now = datetime.now(UTC)
        state = OIDCStateRecord(
            state=token_urlsafe(24),
            nonce=token_urlsafe(24),
            method_name=method_name,
            host=host,
            next_url=next_url,
            created_at=now,
            expires_at=now + timedelta(minutes=self.oidc_state_ttl_minutes),
        )
        self.storage.save_oidc_state(state)
        return state

    def consume_oidc_state(self, state_value: str) -> OIDCStateRecord | None:
        oidc_state = self.storage.get_oidc_state(state_value)
        if not oidc_state:
            return None
        self.storage.delete_oidc_state(state_value)
        if oidc_state.expires_at <= datetime.now(UTC):
            return None
        return oidc_state
