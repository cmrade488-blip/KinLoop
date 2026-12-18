"""Account lifecycle: signup, email verification, login, refresh rotation and logout.

Routers stay thin: everything that touches the database or crypto lives here.
"""

import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models import Device, EmailVerification, RefreshToken, User
from app.services import otp, passwords, tokens
from app.services.email import EmailSender, OutgoingEmail

log = logging.getLogger("kinloop.auth")

VERIFICATION_SUBJECT = "Your KinLoop verification code"


@dataclass(frozen=True)
class TokenPair:
    """What the login and refresh endpoints return."""

    access_token: str
    refresh_token: str
    expires_in: int


def normalise_email(email: str) -> str:
    """Stored form of the login identifier: trimmed and lowercase."""
    return email.strip().lower()


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    return (
        await session.execute(select(User).where(User.email == normalise_email(email)))
    ).scalar_one_or_none()


async def signup(
    session: AsyncSession,
    sender: EmailSender,
    settings: Settings,
    *,
    email: str,
    password: str,
    display_name: str,
) -> None:
    """Create an unverified account (or re-open a pending one) and send a fresh code.

    The caller cannot observe any difference between "new account" and "existing
    account": the endpoint always answers with the same body, and the code only ever
    goes to the address that owns the mailbox. A verified or disabled account is left
    completely untouched and no mail is sent for it.
    """
    email = normalise_email(email)
    now = datetime.now(UTC)
    user = await get_user_by_email(session, email)
    code: str | None = None

    if user is None:
        user = User(
            email=email,
            password_hash=passwords.hash_password(password),
            display_name=display_name.strip(),
        )
        session.add(user)
        await session.flush()
        code = await _stage_verification_code(session, settings, user, now)
    elif user.disabled_at is None and user.email_verified_at is None:
        # Re-signup before verification: the latest attempt wins, otherwise a user who
        # picked the wrong password would be locked out (there is no reset flow yet).
        user.password_hash = passwords.hash_password(password)
        user.display_name = display_name.strip()
        code = await _stage_verification_code(session, settings, user, now)

    await session.commit()
    if code is not None:
        await sender.send(
            OutgoingEmail(
                to=user.email,
                subject=VERIFICATION_SUBJECT,
                body=(
                    f"Hi {user.display_name},\n\n"
                    f"Your KinLoop verification code is {code}.\n"
                    f"It expires in {settings.otp_ttl_minutes} minutes.\n\n"
                    "If you did not request this, you can ignore this message.\n"
                ),
            )
        )


async def _stage_verification_code(
    session: AsyncSession,
    settings: Settings,
    user: User,
    now: datetime,
) -> str:
    """Invalidate any outstanding code, store a new hash and return the plaintext code."""
    await session.execute(
        update(EmailVerification)
        .where(
            EmailVerification.user_id == user.id,
            EmailVerification.used_at.is_(None),
        )
        .values(used_at=now)
    )
    code = otp.generate_code()
    session.add(
        EmailVerification(
            user_id=user.id,
            code_hash=otp.hash_code(code),
            expires_at=now + timedelta(minutes=settings.otp_ttl_minutes),
        )
    )
    return code


async def verify_email(
    session: AsyncSession,
    settings: Settings,
    *,
    email: str,
    code: str,
) -> bool:
    """Consume a verification code. Every failure looks identical to the caller."""
    now = datetime.now(UTC)
    user = await get_user_by_email(session, email)
    if user is None:
        return False

    row = (
        await session.execute(
            select(EmailVerification)
            .where(
                EmailVerification.user_id == user.id,
                EmailVerification.used_at.is_(None),
            )
            .order_by(EmailVerification.created_at.desc())
            .limit(1)
            .with_for_update()
        )
    ).scalar_one_or_none()
    if row is None:
        return False
    if row.expires_at <= now:
        return False
    if row.attempts >= settings.otp_max_attempts:
        row.used_at = now
        await session.commit()
        return False

    if not otp.verify_code(code, row.code_hash):
        row.attempts += 1
        if row.attempts >= settings.otp_max_attempts:
            row.used_at = now
        await session.commit()
        return False

    row.used_at = now
    user.email_verified_at = now
    await session.commit()
    log.info("email verified", extra={"user_id": str(user.id)})
    return True


async def login(
    session: AsyncSession,
    settings: Settings,
    *,
    email: str,
    password: str,
    device_id: uuid.UUID | None = None,
) -> TokenPair | None:
    """Issue a token pair, or None for every failure (unknown, wrong, unverified, disabled)."""
    user = await get_user_by_email(session, email)
    if user is None:
        passwords.equalize_password_timing(password)
        return None
    if not passwords.verify_password(password, user.password_hash):
        return None
    if user.email_verified_at is None or user.disabled_at is not None:
        return None
    return await _issue_token_pair(session, settings, user, device_id=device_id)


async def rotate_refresh_token(
    session: AsyncSession,
    settings: Settings,
    *,
    raw_token: str,
) -> TokenPair | None:
    """Rotate a refresh token. Reuse of a used token revokes the whole family."""
    now = datetime.now(UTC)
    digest = tokens.hash_refresh_token(raw_token)
    row = (
        await session.execute(
            select(RefreshToken).where(RefreshToken.token_hash == digest).with_for_update()
        )
    ).scalar_one_or_none()
    if row is None or row.revoked_at is not None:
        return None
    if row.used_at is not None:
        # Replay of an already-rotated token: assume theft and kill every token in
        # this family, including the newest one.
        await _revoke_family(session, row.family_id, now)
        await session.commit()
        log.warning("refresh token reuse detected", extra={"family_id": str(row.family_id)})
        return None
    if row.expires_at <= now:
        return None

    user = await session.get(User, row.user_id)
    if user is None or user.disabled_at is not None:
        await _revoke_family(session, row.family_id, now)
        await session.commit()
        return None

    row.used_at = now
    new_raw, new_digest = tokens.generate_refresh_token()
    session.add(
        RefreshToken(
            user_id=row.user_id,
            family_id=row.family_id,
            token_hash=new_digest,
            device_id=row.device_id,
            expires_at=now + timedelta(days=settings.refresh_token_days),
        )
    )
    await session.commit()
    return TokenPair(
        access_token=tokens.create_access_token(row.user_id, settings),
        refresh_token=new_raw,
        expires_in=settings.access_token_minutes * 60,
    )


async def revoke_refresh_family(session: AsyncSession, *, raw_token: str) -> None:
    """Revoke every refresh token in the family the presented token belongs to."""
    now = datetime.now(UTC)
    digest = tokens.hash_refresh_token(raw_token)
    row = (
        await session.execute(select(RefreshToken).where(RefreshToken.token_hash == digest))
    ).scalar_one_or_none()
    if row is None:
        return
    await _revoke_family(session, row.family_id, now)
    await session.commit()


async def _issue_token_pair(
    session: AsyncSession,
    settings: Settings,
    user: User,
    *,
    device_id: uuid.UUID | None,
) -> TokenPair:
    # Only link a device that exists, belongs to this user and is not revoked;
    # anything else simply leaves the tokens unlinked (no new failure mode for login).
    linked_device: uuid.UUID | None = None
    if device_id is not None:
        device = await session.get(Device, device_id)
        if device is not None and device.user_id == user.id and device.revoked_at is None:
            linked_device = device.id
    raw, digest = tokens.generate_refresh_token()
    session.add(
        RefreshToken(
            user_id=user.id,
            family_id=uuid.uuid4(),
            token_hash=digest,
            device_id=linked_device,
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
        )
    )
    await session.commit()
    return TokenPair(
        access_token=tokens.create_access_token(user.id, settings),
        refresh_token=raw,
        expires_in=settings.access_token_minutes * 60,
    )


async def _revoke_family(session: AsyncSession, family_id: uuid.UUID, now: datetime) -> None:
    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.family_id == family_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=now)
    )
