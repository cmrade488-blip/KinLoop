"""Audit rows for device events. Never stores bodies, nonces or key material."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditLog


async def record(
    session: AsyncSession,
    *,
    actor_user_id: uuid.UUID,
    action: str,
    target_device_id: uuid.UUID | None = None,
    ip: str | None = None,
) -> None:
    """Persist one audit row immediately (it must survive a later ApiError raise)."""
    session.add(
        AuditLog(
            actor_user_id=actor_user_id,
            action=action,
            target_device_id=target_device_id,
            ip=ip,
        )
    )
    await session.commit()
