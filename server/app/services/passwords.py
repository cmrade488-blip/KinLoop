"""Argon2id password hashing. Plaintext passwords never leave this module."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

# Pre-computed Argon2id hash used to burn the same work factor when the email is
# unknown, so "no such account" and "wrong password" take comparable time.
_DUMMY_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=4$APZDIeQdePMSv2ds/ajKgA$"
    "oaHIQ6fdJAm2SwyCo1Nu5vmDXpvmOI5Vys7IrO1COXc"
)

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Hash a password with Argon2id (salt is generated per call)."""
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Constant-work password check. Returns False for any malformed hash."""
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def equalize_password_timing(password: str) -> None:
    """Run a real Argon2id verification against a dummy hash and discard the result."""
    try:
        _hasher.verify(_DUMMY_HASH, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        pass
