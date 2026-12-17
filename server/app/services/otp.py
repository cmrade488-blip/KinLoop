"""Six-digit email verification codes: generation, hashing and constant-time checks."""

import hashlib
import hmac
import secrets

_DIGITS = "0123456789"
CODE_LENGTH = 6


def generate_code() -> str:
    """Cryptographically random6-digit code (no modulo bias:10 choices per position)."""
    return "".join(secrets.choice(_DIGITS) for _ in range(CODE_LENGTH))


def hash_code(code: str) -> str:
    """SHA-256 of the code; only the hex digest is ever stored."""
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def verify_code(code: str, code_hash: str) -> bool:
    """Constant-time comparison of a presented code against the stored hash."""
    return hmac.compare_digest(hash_code(code), code_hash)
