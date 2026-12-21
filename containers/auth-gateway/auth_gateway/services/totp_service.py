import base64
import binascii
import hashlib
import logging
import time
from datetime import datetime

import pyotp

logger = logging.getLogger("uvicorn.error")

VALID_WINDOW = 1
MIN_SECRET_BITS = 128
# (secret hash, time step) of codes already accepted, so a code cannot be used twice
_used_codes: dict[tuple[str, int], float] = {}


def _forget_expired_codes(now: float, interval: int) -> None:
    oldest = now - interval * (2 * VALID_WINDOW + 2)
    for key, used_at in list(_used_codes.items()):
        if used_at < oldest:
            del _used_codes[key]


def secret_length_bits(secret: str) -> int:
    padding = "=" * (-len(secret) % 8)
    return len(base64.b32decode(secret + padding, casefold=True)) * 8


def verify_totp(secret: str, token: str) -> bool:
    normalized_secret = secret.strip()
    normalized_token = token.strip().replace(" ", "")
    if not normalized_secret or not normalized_token:
        return False
    try:
        length_bits = secret_length_bits(normalized_secret)
    except (binascii.Error, ValueError):
        logger.warning("TOTP secret rejected: not a valid Base32 string.")
        return False
    if length_bits < MIN_SECRET_BITS:
        logger.warning("TOTP secret rejected: %d bits, at least %d are required. Generate a new secret with at least 26 Base32 characters.", length_bits, MIN_SECRET_BITS)
        return False
    totp = pyotp.TOTP(normalized_secret)

    now = time.time()
    _forget_expired_codes(now, totp.interval)
    secret_hash = hashlib.sha256(normalized_secret.encode()).hexdigest()
    current_step = totp.timecode(datetime.fromtimestamp(now))
    for offset in range(-VALID_WINDOW, VALID_WINDOW + 1):
        step = current_step + offset
        if pyotp.utils.strings_equal(normalized_token, totp.generate_otp(step)):
            if (secret_hash, step) in _used_codes:
                logger.warning("TOTP code reuse rejected.")
                return False
            _used_codes[(secret_hash, step)] = now
            return True
    return False
