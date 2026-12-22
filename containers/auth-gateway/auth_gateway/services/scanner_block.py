import ipaddress
import time

from auth_gateway.services.resolver import normalize_path

# Clients that opened a bait path, by application, with the end of the block. Lost on restart, kept on config reload.
_blocked_clients: dict[tuple[str, str], float] = {}


def is_bait_path(path: str, bait_paths: list[str]) -> bool:
    """Bait paths are exact, or include everything below them when they end with /*."""
    path = normalize_path(path).lower()
    for bait_path in bait_paths:
        bait_base = normalize_path(bait_path.removesuffix("/*")).lower()
        if bait_base == "/":
            # It would block everyone who opens the application
            continue
        if path == bait_base or (bait_path.endswith("/*") and path.startswith(f"{bait_base}/")):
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


def block_client(application_id: str, client: str, minutes: int) -> None:
    now = time.time()
    for key, blocked_until in list(_blocked_clients.items()):
        if blocked_until <= now:
            del _blocked_clients[key]
    _blocked_clients[(application_id, client)] = now + minutes * 60


def is_blocked(application_id: str, client: str) -> bool:
    return _blocked_clients.get((application_id, client), 0) > time.time()
