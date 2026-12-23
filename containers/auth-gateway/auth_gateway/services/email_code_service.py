import asyncio
import logging
import re
import smtplib
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from secrets import compare_digest, randbelow, token_urlsafe

from auth_gateway.limiter import allow_code_email, clear_code_emails
from auth_gateway.models.auth import EmailSettingsModel
from auth_gateway.models.session import EmailCodeRecord
from auth_gateway.storage.sqlite import SQLiteStorage

logger = logging.getLogger("uvicorn.error")

CODE_TTL_MINUTES = 10
MAX_CODE_ATTEMPTS = 5
SMTP_TIMEOUT_SECONDS = 10
EMAIL_PATTERN = re.compile(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9-]{2,63}")


def normalize_email(email: str) -> str | None:
    """Address in lowercase, or None when it is not a single valid address."""
    normalized_email = email.strip().lower()
    if len(normalized_email) > 254 or not EMAIL_PATTERN.fullmatch(normalized_email):
        return None
    return normalized_email


def build_message(email_settings: EmailSettingsModel, recipient: str, code: str, application_name: str, host: str) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = " ".join(f"Sign-in code for {application_name}".split())
    message["From"] = email_settings.from_address
    message["To"] = recipient
    message["Date"] = formatdate(localtime=True)
    message["Message-ID"] = make_msgid(domain=email_settings.from_address.rpartition("@")[2])
    # Keeps vacation replies from answering the message
    message["Auto-Submitted"] = "auto-generated"
    message.set_content(
        f"Your sign-in code is: {code}\n\n"
        f"Enter it on the page that requested it, at {host}. It is valid for {CODE_TTL_MINUTES} minutes.\n\n"
        "If you did not request this code, ignore this message. Do not share the code with anyone.\n"
    )
    return message


def deliver(email_settings: EmailSettingsModel, message: EmailMessage) -> None:
    """Send with the same encryption options of the WireGuard WebAdmin."""
    smtp_class = smtplib.SMTP_SSL if email_settings.encryption == "ssl" else smtplib.SMTP
    with smtp_class(email_settings.host, email_settings.port, timeout=SMTP_TIMEOUT_SECONDS) as server:
        if email_settings.encryption == "tls":
            server.starttls()
        if email_settings.username and email_settings.password and email_settings.encryption != "noauth":
            server.login(email_settings.username, email_settings.password)
        server.send_message(message)


class EmailCodeService:
    def __init__(self, storage: SQLiteStorage):
        self.storage = storage
        self._deliveries: set[asyncio.Task] = set()

    def get_code(self, request_id: str | None, application_id: str) -> EmailCodeRecord | None:
        """Code requested by the browser in the application, while it can still be used."""
        if not request_id:
            return None
        email_code = self.storage.get_email_code(request_id, datetime.now(UTC), MAX_CODE_ATTEMPTS)
        return email_code if email_code and email_code.application_id == application_id else None

    def request_code(self, request_id: str | None, application_id: str, method_name: str, email: str) -> tuple[EmailCodeRecord, bool]:
        """
        Return the code and whether the address can still receive a message in this hour. Asking again in the same
        browser renews the current code, so any of the messages received works. The wrong attempts are kept,
        otherwise asking again would give unlimited attempts.
        """
        can_send = allow_code_email(application_id, email)
        expires_at = datetime.now(UTC) + timedelta(minutes=CODE_TTL_MINUTES)
        email_code = self.get_code(request_id, application_id)
        if email_code and (email_code.method_name, email_code.email) == (method_name, email):
            if can_send:
                self.storage.renew_email_code(email_code.request_id, expires_at)
            return email_code, can_send
        email_code = EmailCodeRecord(
            request_id=token_urlsafe(32),
            application_id=application_id,
            method_name=method_name,
            email=email,
            code=f"{randbelow(1_000_000):06d}",
            expires_at=expires_at,
        )
        self.storage.save_email_code(email_code)
        return email_code, can_send

    def use_code(self, email_code: EmailCodeRecord, submitted_code: str) -> bool:
        """Count the attempt and delete the code when it is right."""
        if not self.storage.count_email_code_attempt(email_code.request_id, MAX_CODE_ATTEMPTS):
            return False
        normalized_code = re.sub(r"[\s-]", "", submitted_code)
        if not compare_digest(normalized_code.encode(), email_code.code.encode()):
            return False
        if not self.storage.delete_email_code(email_code.request_id):
            return False
        clear_code_emails(email_code.application_id, email_code.email)
        return True

    def send_code(self, email_settings: EmailSettingsModel, email_code: EmailCodeRecord, application_name: str, host: str) -> None:
        """Send in the background: waiting for the SMTP server would tell which addresses are allowed."""
        delivery = asyncio.create_task(self._deliver(email_settings, email_code, application_name, host))
        self._deliveries.add(delivery)
        delivery.add_done_callback(self._deliveries.discard)

    async def _deliver(self, email_settings: EmailSettingsModel, email_code: EmailCodeRecord, application_name: str, host: str) -> None:
        try:
            message = build_message(email_settings, email_code.email, email_code.code, application_name, host)
            await asyncio.to_thread(deliver, email_settings, message)
        except Exception as error:
            logger.error("AUTH email code could not be sent to '%s': %s: %s", email_code.email, type(error).__name__, error)
            # A failure of the server must not use the messages of the address
            clear_code_emails(email_code.application_id, email_code.email)
        else:
            logger.info("AUTH email code sent to '%s'", email_code.email)
