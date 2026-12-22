import logging
from datetime import UTC, datetime
from pathlib import Path

from auth_gateway.config_loader import RuntimeConfigStore
from auth_gateway.limiter import clear_login_failures, get_increased_challenges, get_limited_clients
from auth_gateway.models.runtime import RuntimeConfig
from auth_gateway.services.resolver import resolve_security
from auth_gateway.services.scanner_block import get_blocked_clients, is_exempt, unblock_client
from auth_gateway.services.state_file import StateFile

logger = logging.getLogger("uvicorn.error")

MAX_PUBLISHED_RESTRICTIONS = 5000


def _format_time(timestamp: float) -> str:
    return datetime.fromtimestamp(int(timestamp), UTC).isoformat()


class RestrictionSnapshot:
    """
    Restricted clients published for the WireGuard WebAdmin, which sends back the ones to release. Like the
    sessions, the file is read by Django on the primary server and reported by the cluster agent on workers.
    """

    def __init__(self, config_store: RuntimeConfigStore, path: Path):
        self.config_store = config_store
        self.state_file = StateFile(path)
        # A release stays in the configuration for a while and must not clear restrictions applied after it
        self._applied_releases: set[str] = set()

    def _apply_releases(self, runtime_config: RuntimeConfig) -> None:
        for release in runtime_config.released_clients:
            if release.id in self._applied_releases:
                continue
            unblock_client(release.application, release.client)
            security = resolve_security(runtime_config, release.application)
            clear_login_failures(release.application, release.client, security)
            self._applied_releases.add(release.id)
            logger.info("RESTRICTION released for %s on %s", release.client, release.application)

    @staticmethod
    def _get_restrictions(runtime_config: RuntimeConfig) -> list[dict]:
        """Restrictions in effect, only the strongest one of each client in each application."""
        restrictions = {}
        for (application_id, client), multiplier, failures, failed_at, expires_at in get_increased_challenges(runtime_config):
            restrictions[(application_id, client)] = {
                "reason": "proof_of_work",
                "multiplier": multiplier,
                "failures": failures,
                "started_at": _format_time(failed_at),
                "expires_at": _format_time(expires_at),
            }
        for (application_id, client), failures, limited_at, expires_at in get_limited_clients(runtime_config):
            restrictions[(application_id, client)] = {
                "reason": "brute_force",
                "failures": failures,
                "started_at": _format_time(limited_at),
                "expires_at": _format_time(expires_at),
            }
        for (application_id, client), block in get_blocked_clients():
            security = resolve_security(runtime_config, application_id)
            if not security.scanner_block_enabled or is_exempt(client, security.exempt_networks):
                continue
            restrictions[(application_id, client)] = {
                "reason": "honeypot",
                "path": block.path,
                "started_at": _format_time(block.blocked_at),
                "expires_at": _format_time(block.blocked_until),
            }
        entries = [
            {"application": application_id, "client": client, **restriction}
            for (application_id, client), restriction in restrictions.items()
            if application_id in runtime_config.applications
        ]
        entries.sort(key=lambda entry: (entry["started_at"], entry["application"], entry["client"]), reverse=True)
        return entries[:MAX_PUBLISHED_RESTRICTIONS]

    def refresh(self) -> None:
        runtime_config = self.config_store.get()
        self._apply_releases(runtime_config)
        self.state_file.write({"restrictions": self._get_restrictions(runtime_config)})
