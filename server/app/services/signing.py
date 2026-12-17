"""ECDSA P-256 request signatures. Scheme: docs/security/device-identity.md.

The signed string is UTF-8, newline separated:

    METHOD
    PATH_WITH_QUERY
    X-Timestamp
    X-Nonce
    SHA256_HEX(body)      # exact raw bytes; empty body -> hash of empty string
"""

import base64
import binascii
import hashlib
from datetime import UTC, datetime

from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from redis.asyncio import Redis

MIN_NONCE_BYTES = 16


class SignatureError(Exception):
    """A request failed signature validation. `reason` is machine-readable."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason
        self.message = message


def body_sha256_hex(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def canonical_string(
    method: str,
    path_with_query: str,
    timestamp: str,
    nonce: str,
    body: bytes,
) -> bytes:
    """Exactly what the client must sign (and what the server re-computes)."""
    lines = (method.upper(), path_with_query, timestamp, nonce, body_sha256_hex(body))
    return "\n".join(lines).encode("utf-8")


def verify_signature(public_key_b64: str, signature_b64: str, message: bytes) -> bool:
    """True only when `signature_b64` is a valid DER ECDSA P-256/SHA-256 signature."""
    try:
        key = _load_public_key(public_key_b64)
        signature = base64.b64decode(signature_b64, validate=True)
        key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
    except (ValueError, binascii.Error, InvalidSignature, UnsupportedAlgorithm, TypeError):
        return False
    return True


def _load_public_key(public_key_b64: str) -> ec.EllipticCurvePublicKey:
    der = base64.b64decode(public_key_b64, validate=True)
    key = serialization.load_der_public_key(der)
    if not isinstance(key, ec.EllipticCurvePublicKey) or key.curve.name != "secp256r1":
        raise ValueError("expected an ECDSA P-256 public key")
    return key


def decode_nonce(nonce: str) -> bytes:
    """base64url (padding optional) of at least 16 random bytes."""
    padded = nonce + "=" * (-len(nonce) % 4)
    try:
        raw = base64.urlsafe_b64decode(padded)
    except (binascii.Error, ValueError) as exc:
        raise SignatureError("nonce", "X-Nonce must be base64url of 16+ random bytes.") from exc
    if len(raw) < MIN_NONCE_BYTES:
        raise SignatureError("nonce", "X-Nonce must be base64url of 16+ random bytes.")
    return raw


def check_timestamp(timestamp: str, *, now: datetime, window_seconds: int) -> None:
    try:
        epoch = int(timestamp)
    except ValueError as exc:
        raise SignatureError("timestamp", "X-Timestamp must be unix seconds.") from exc
    skew = abs(now.timestamp() - epoch)
    if skew > window_seconds:
        raise SignatureError("timestamp", "X-Timestamp is outside the allowed window.")


async def consume_nonce(redis: Redis, nonce: str, *, ttl_seconds: int) -> None:
    """Reject a nonce that was already seen (Redis SET NX with a TTL)."""
    fresh = await redis.set(f"sig:nonce:{nonce}", "1", nx=True, ex=ttl_seconds)
    if fresh is None:
        raise SignatureError("nonce", "X-Nonce has already been used.")


async def verify_signed_request(
    *,
    redis: Redis,
    public_key_b64: str,
    method: str,
    path_with_query: str,
    timestamp: str,
    nonce: str,
    signature: str,
    body: bytes,
    now: datetime,
    window_seconds: int,
    nonce_ttl_seconds: int,
) -> None:
    """Run the full scheme. Raises SignatureError on the first failed check."""
    if not timestamp or not nonce or not signature:
        raise SignatureError("headers", "Missing X-Timestamp, X-Nonce or X-Signature.")
    check_timestamp(timestamp, now=now, window_seconds=window_seconds)
    decode_nonce(nonce)
    await consume_nonce(redis, nonce, ttl_seconds=nonce_ttl_seconds)
    message = canonical_string(method, path_with_query, timestamp, nonce, body)
    if not verify_signature(public_key_b64, signature, message):
        raise SignatureError("signature", "Request signature does not verify.")


def utc_now() -> datetime:
    return datetime.now(UTC)
