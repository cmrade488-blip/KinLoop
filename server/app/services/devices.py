"""Device registration, listing, patching and revocation (M1 slice 2)."""

import uuid
from datetime import UTC, datetime
from typing import cast

from redis.asyncio import Redis
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import ApiError
from app.models import Device, RefreshToken, User
from app.services import audit

_IDEM_PREFIX = "idem:device:"


class Unset:
    """Distinguishes 'field not sent' from an explicit null in a PATCH body."""


UNSET = Unset()


async def register_device(
    session: AsyncSession,
    redis: Redis,
    settings: Settings,
    *,
    user: User,
    device_id: uuid.UUID,
    name: str,
    public_key: str,
    platform: str,
    app_version: str,
    fcm_token: str | None,
    idempotency_key: str | None,
    ip: str | None = None,
) -> tuple[Device, bool]:
    """Create a device, or return the existing one.

    Returns ``(device, created)``. Retries are idempotent: the same
    ``Idempotency-Key``, or the same ``device_id`` with the same ``public_key`` and
    owner, return the original row. A different key or a different owner for the same
    ``device_id`` is a conflict (409).
    """
    if idempotency_key:
        cached = await redis.get(f"{_IDEM_PREFIX}{user.id}:{idempotency_key}")
        if cached is not None:
            # decode_responses=True: the client returns str (typed as bytes | None).
            device = await session.get(Device, uuid.UUID(cast(str, cached)))
            if device is not None:
                return device, False

    existing = await session.get(Device, device_id)
    if existing is not None:
        _ensure_same_device(existing, user=user, public_key=public_key)
        device, created = existing, False
    else:
        device = Device(
            id=device_id,
            user_id=user.id,
            name=name,
            public_key=public_key,
            platform=platform,
            app_version=app_version,
            fcm_token=fcm_token,
        )
        session.add(device)
        try:
            await session.commit()
        except IntegrityError:
            # Lost a race, or the public_key/device_id is taken: re-read and decide.
            await session.rollback()
            raced = await session.get(Device, device_id)
            if raced is None:
                raise ApiError(
                    409,
                    "device_conflict",
                    "This public key is already registered to another device.",
                ) from None
            _ensure_same_device(raced, user=user, public_key=public_key)
            device, created = raced, False
        else:
            created = True
            await audit.record(
                session,
                actor_user_id=user.id,
                action="device.register",
                target_device_id=device.id,
                ip=ip,
            )

    if idempotency_key:
        await redis.set(
            f"{_IDEM_PREFIX}{user.id}:{idempotency_key}",
            str(device.id),
            ex=settings.idempotency_ttl_seconds,
        )
    return device, created


def _ensure_same_device(device: Device, *, user: User, public_key: str) -> None:
    if device.user_id != user.id or device.public_key != public_key:
        raise ApiError(
            409,
            "device_conflict",
            "A different device already uses this device id.",
        )


async def list_devices(session: AsyncSession, user: User) -> list[Device]:
    result = await session.execute(
        select(Device).where(Device.user_id == user.id).order_by(Device.created_at)
    )
    return list(result.scalars())


async def get_owned_device(
    session: AsyncSession, user: User, device_id: uuid.UUID
) -> Device | None:
    """Load a device only if it exists and belongs to `user` (404 otherwise, no IDOR)."""
    device = await session.get(Device, device_id)
    if device is None or device.user_id != user.id:
        return None
    return device


async def patch_device(
    session: AsyncSession,
    device: Device,
    *,
    name: str | None = None,
    fcm_token: str | None | Unset = UNSET,
    app_version: str | None = None,
) -> Device:
    """Apply only the fields the client actually sent (PATCH semantics)."""
    if name is not None:
        device.name = name
    if not isinstance(fcm_token, Unset):
        device.fcm_token = fcm_token
    if app_version is not None:
        device.app_version = app_version
    await session.commit()
    return device


async def revoke_device(session: AsyncSession, device: Device, *, ip: str | None = None) -> Device:
    """Soft-revoke the device and kill every refresh token issued for it."""
    now = datetime.now(UTC)
    if device.revoked_at is None:
        device.revoked_at = now
        await session.execute(
            update(RefreshToken)
            .where(
                RefreshToken.device_id == device.id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        await session.commit()
        await audit.record(
            session,
            actor_user_id=device.user_id,
            action="device.revoke",
            target_device_id=device.id,
            ip=ip,
        )
    return device
