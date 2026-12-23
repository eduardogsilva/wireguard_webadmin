import ipaddress
import time
from dataclasses import dataclass

from auth_gateway.services.resolver import normalize_path

MAX_BLOCK_PATH_LENGTH = 200


@dataclass(frozen=True)
class ScannerBlock:
    blocked_at: float
    blocked_until: float
    path: str


# Clients that opened a bait path, by application. Lost on restart, kept on config reload.
_blocked_clients: dict[tuple[str, str], ScannerBlock] = {}


def is_bait_path(path: str, bait_paths: list[str]) -> bool:
    """Bait paths are exact, or a prefix when they end with *. /admin/* also includes /admin itself."""
    path = normalize_path(path).lower()
    for bait_path in bait_paths:
        # Normalized with the * in place, otherwise /.* would become /
        bait_path = normalize_path(bait_path).lower()
        if path == bait_path:
            return True
        if bait_path.endswith("*"):
            prefix = bait_path[:-1]
            if path.startswith(prefix) or f"{path}/" == prefix:
                return True
    return False


def is_exempt(client_ip: str, exempt_networks: list[str]) -> bool:
    try:
        address = ipaddress.ip_address(client_ip)
    except ValueError:
        return False
    if address.version == 6 and address.ipv4_mapped:
        address = address.ipv4_mapped
    return any(address in ipaddress.ip_network(network, strict=False) for network in exempt_networks)


def block_client(application_id: str, client: str, minutes: int, path: str) -> None:
    now = time.time()
    for key, block in list(_blocked_clients.items()):
        if block.blocked_until <= now:
            _blocked_clients.pop(key, None)
    _blocked_clients[(application_id, client)] = ScannerBlock(now, now + minutes * 60, path[:MAX_BLOCK_PATH_LENGTH])


def is_blocked(application_id: str, client: str) -> bool:
    block = _blocked_clients.get((application_id, client))
    return bool(block and block.blocked_until > time.time())


def unblock_client(application_id: str, client: str) -> None:
    _blocked_clients.pop((application_id, client), None)


def get_blocked_clients() -> list[tuple[tuple[str, str], ScannerBlock]]:
    now = time.time()
    return [(key, block) for key, block in list(_blocked_clients.items()) if block.blocked_until > now]
