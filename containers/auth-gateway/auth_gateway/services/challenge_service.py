import base64
import hashlib
import hmac
import json
import os
import secrets
import time

CHALLENGE_TTL_SECONDS = 300  # 5 minutes
# Time to solve the challenge: slow phones may take more than a minute with the highest difficulty
SOLUTION_TTL_SECONDS = 600  # 10 minutes
CHALLENGE_COOKIE_NAME = "auth_gateway_challenge"
# Nonces of challenge cookies revoked after a failed login: a script keeping the old cookie must solve a new challenge
_revoked_nonces: dict[str, float] = {}
# Challenges already solved, with their expiration: each solution is accepted only once
_used_challenges: dict[str, float] = {}


def generate_altcha_challenge(hmac_key: str, application_id: str, max_number: int) -> dict:
    # The signed challenge covers the salt. The final separator keeps digits from moving between the salt and the number.
    salt = f"{os.urandom(12).hex()}.{int(time.time()) + SOLUTION_TTL_SECONDS}.{application_id}."
    number = secrets.randbelow(max_number)
    challenge = hashlib.sha256(f"{salt}{number}".encode()).hexdigest()
    signature = hmac.new(hmac_key.encode(), challenge.encode(), hashlib.sha256).hexdigest()
    return {
        "algorithm": "SHA-256",
        "challenge": challenge,
        "salt": salt,
        "signature": signature,
        "maxnumber": max_number,
    }


def _use_challenge(challenge: str, expires_at: float) -> bool:
    """Return False when the challenge was already used."""
    now = time.time()
    for used_challenge, used_expires_at in list(_used_challenges.items()):
        if used_expires_at < now:
            del _used_challenges[used_challenge]
    if challenge in _used_challenges:
        return False
    _used_challenges[challenge] = expires_at
    return True


def verify_altcha_solution(payload_b64: str, hmac_key: str, application_id: str) -> bool:
    try:
        padding = (4 - len(payload_b64) % 4) % 4
        data = base64.b64decode(payload_b64 + "=" * padding)
        payload = json.loads(data.decode())
        algorithm = payload.get("algorithm", "")
        challenge = payload.get("challenge", "")
        salt = payload.get("salt", "")
        number = payload.get("number")
        signature = payload.get("signature", "")
        if algorithm != "SHA-256" or not all([challenge, salt, signature, number is not None]):
            return False
        expected_sig = hmac.new(hmac_key.encode(), challenge.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected_sig, signature):
            return False
        computed = hashlib.sha256(f"{salt}{number}".encode()).hexdigest()
        if not hmac.compare_digest(computed, challenge):
            return False
        nonce, expires_at, challenge_application_id, separator = salt.split(".")
        if challenge_application_id != application_id or separator or int(expires_at) < time.time():
            return False
        return _use_challenge(challenge, int(expires_at))
    except Exception:
        return False


def generate_challenge_cookie(secret: str, application_id: str) -> str:
    timestamp = str(int(time.time()))
    nonce = os.urandom(8).hex()
    message = f"{timestamp}.{application_id}.{nonce}"
    sig = hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()
    return f"{message}.{sig}"


def verify_challenge_cookie(cookie_value: str, secret: str, application_id: str) -> bool:
    try:
        last_dot = cookie_value.rfind(".")
        if last_dot == -1:
            return False
        message = cookie_value[:last_dot]
        sig = cookie_value[last_dot + 1:]
        expected_sig = hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected_sig, sig):
            return False
        timestamp, cookie_application_id, nonce = message.split(".")
        if cookie_application_id != application_id or nonce in _revoked_nonces:
            return False
        return (time.time() - int(timestamp)) < CHALLENGE_TTL_SECONDS
    except Exception:
        return False


def revoke_challenge_cookie(cookie_value: str | None) -> None:
    """Make a challenge cookie invalid before it expires."""
    now = time.time()
    for nonce, revoked_at in list(_revoked_nonces.items()):
        if now - revoked_at > CHALLENGE_TTL_SECONDS:
            del _revoked_nonces[nonce]
    parts = (cookie_value or "").split(".")
    if len(parts) == 4 and parts[2]:
        _revoked_nonces[parts[2]] = now
