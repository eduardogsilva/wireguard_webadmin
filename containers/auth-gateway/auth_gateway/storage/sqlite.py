import json
import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path

from auth_gateway.models.session import EmailCodeRecord, OIDCStateRecord, SessionRecord


class SQLiteStorage:
    def __init__(self, database_path: Path):
        self.database_path = database_path
        self._lock = threading.Lock()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    username TEXT,
                    email TEXT,
                    subject TEXT,
                    groups_json TEXT NOT NULL,
                    auth_factors_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS oidc_states (
                    state TEXT PRIMARY KEY,
                    nonce TEXT NOT NULL,
                    method_name TEXT NOT NULL,
                    host TEXT NOT NULL,
                    next_url TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS email_codes (
                    request_id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL,
                    method_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    code TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    expires_at TEXT NOT NULL
                )
                """
            )
            connection.commit()

    @staticmethod
    def _to_iso(value: datetime) -> str:
        return value.astimezone(UTC).isoformat()

    @staticmethod
    def _from_iso(value: str) -> datetime:
        return datetime.fromisoformat(value)

    def save_session(self, session: SessionRecord) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO sessions (
                    session_id, created_at, updated_at, expires_at, username, email, subject,
                    groups_json, auth_factors_json, metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session.session_id,
                    self._to_iso(session.created_at),
                    self._to_iso(session.updated_at),
                    self._to_iso(session.expires_at),
                    session.username,
                    session.email,
                    session.subject,
                    json.dumps(session.groups),
                    json.dumps(session.auth_factors),
                    json.dumps(session.metadata),
                ),
            )
            connection.commit()

    def get_session(self, session_id: str) -> SessionRecord | None:
        with self._lock, self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if not row:
            return None
        return self._session_from_row(row)

    def _session_from_row(self, row: sqlite3.Row) -> SessionRecord:
        return SessionRecord(
            session_id=row["session_id"],
            created_at=self._from_iso(row["created_at"]),
            updated_at=self._from_iso(row["updated_at"]),
            expires_at=self._from_iso(row["expires_at"]),
            username=row["username"],
            email=row["email"],
            subject=row["subject"],
            groups=json.loads(row["groups_json"]),
            auth_factors=json.loads(row["auth_factors_json"]),
            metadata=json.loads(row["metadata_json"]),
        )

    def list_sessions(self) -> list[SessionRecord]:
        with self._lock, self._connect() as connection:
            rows = connection.execute("SELECT * FROM sessions ORDER BY created_at").fetchall()
        return [self._session_from_row(row) for row in rows]

    def delete_expired(self, now: datetime) -> None:
        with self._lock, self._connect() as connection:
            connection.execute("DELETE FROM sessions WHERE expires_at <= ?", (self._to_iso(now),))
            connection.execute("DELETE FROM oidc_states WHERE expires_at <= ?", (self._to_iso(now),))
            connection.execute("DELETE FROM email_codes WHERE expires_at <= ?", (self._to_iso(now),))
            connection.commit()

    def delete_session(self, session_id: str) -> None:
        with self._lock, self._connect() as connection:
            connection.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
            connection.commit()

    def save_oidc_state(self, oidc_state: OIDCStateRecord) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO oidc_states (
                    state, nonce, method_name, host, next_url, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    oidc_state.state,
                    oidc_state.nonce,
                    oidc_state.method_name,
                    oidc_state.host,
                    oidc_state.next_url,
                    self._to_iso(oidc_state.created_at),
                    self._to_iso(oidc_state.expires_at),
                ),
            )
            connection.commit()

    def get_oidc_state(self, state: str) -> OIDCStateRecord | None:
        with self._lock, self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM oidc_states WHERE state = ?",
                (state,),
            ).fetchone()
        if not row:
            return None
        return OIDCStateRecord(
            state=row["state"],
            nonce=row["nonce"],
            method_name=row["method_name"],
            host=row["host"],
            next_url=row["next_url"],
            created_at=self._from_iso(row["created_at"]),
            expires_at=self._from_iso(row["expires_at"]),
        )

    def delete_oidc_state(self, state: str) -> None:
        with self._lock, self._connect() as connection:
            connection.execute("DELETE FROM oidc_states WHERE state = ?", (state,))
            connection.commit()

    def save_email_code(self, email_code: EmailCodeRecord) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO email_codes (request_id, application_id, method_name, email, code, expires_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    email_code.request_id,
                    email_code.application_id,
                    email_code.method_name,
                    email_code.email,
                    email_code.code,
                    self._to_iso(email_code.expires_at),
                ),
            )
            connection.commit()

    def get_email_code(self, request_id: str, now: datetime, max_attempts: int) -> EmailCodeRecord | None:
        """Code that can still be used: not expired and below the limit of wrong attempts."""
        with self._lock, self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM email_codes WHERE request_id = ? AND expires_at > ? AND attempts < ?",
                (request_id, self._to_iso(now), max_attempts),
            ).fetchone()
        if not row:
            return None
        return EmailCodeRecord(
            request_id=row["request_id"],
            application_id=row["application_id"],
            method_name=row["method_name"],
            email=row["email"],
            code=row["code"],
            expires_at=self._from_iso(row["expires_at"]),
        )

    def renew_email_code(self, request_id: str, expires_at: datetime) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                "UPDATE email_codes SET expires_at = ? WHERE request_id = ?",
                (self._to_iso(expires_at), request_id),
            )
            connection.commit()

    def count_email_code_attempt(self, request_id: str, max_attempts: int) -> bool:
        """Count an attempt before the code is compared, so simultaneous requests cannot exceed the limit."""
        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                "UPDATE email_codes SET attempts = attempts + 1 WHERE request_id = ? AND attempts < ?",
                (request_id, max_attempts),
            )
            connection.commit()
            return cursor.rowcount == 1

    def delete_email_code(self, request_id: str) -> bool:
        """Return False when the code was already used by another request."""
        with self._lock, self._connect() as connection:
            cursor = connection.execute("DELETE FROM email_codes WHERE request_id = ?", (request_id,))
            connection.commit()
            return cursor.rowcount == 1
