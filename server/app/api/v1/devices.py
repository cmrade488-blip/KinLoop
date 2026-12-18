"""Device registration and management.

Registration must carry a proof-of-possession signature made by the private key
whose public key is in the body; PATCH additionally requires a signed request via
`require_device`.
"""

import uuid

from fastapi import APIRouter, Depends, Header, Request, Response, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    client_ip,
    get_current_user,
    get_redis,
    reject_signature_failure,
    request_path_with_query,
    require_device,
)
from app.core.config import Settings, get_settings
from app.core.errors import ApiError
from app.db import get_session
from app.models import Device, User
from app.schemas.device import (
    DeviceCreateRequest,
    DeviceListResponse,
    DeviceResponse,
    DeviceUpdateRequest,
)
from app.services import devices as device_service
from app.services import signing
from app.services.signing import SignatureError, verify_signed_request

router = APIRouter(prefix="/devices", tags=["devices"])

_MAX_IDEMPOTENCY_KEY = 128


def _as_response(device: Device) -> DeviceResponse:
    return DeviceResponse(
        id=device.id,
        name=device.name,
        public_key=device.public_key,
        platform=device.platform,
        app_version=device.app_version,
        fcm_token=device.fcm_token,
        last_seen_at=device.last_seen_at,
        revoked_at=device.revoked_at,
        created_at=device.created_at,
    )


@router.post("", status_code=status.HTTP_201_CREATED, response_model=DeviceResponse)
async def register(
    body: DeviceCreateRequest,
    request: Request,
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
    settings: Settings = Depends(get_settings),
) -> DeviceResponse:
    """Register a device for the current user. Idempotent; the proof must verify."""
    ip = client_ip(request)
    try:
        if request.headers.get("X-Device-Id", "") != str(body.device_id):
            raise SignatureError("headers", "X-Device-Id must match the device_id in the body.")
        await verify_signed_request(
            redis=redis,
            public_key_b64=body.public_key,
            method=request.method,
            path_with_query=request_path_with_query(request),
            timestamp=request.headers.get("X-Timestamp", ""),
            nonce=request.headers.get("X-Nonce", ""),
            signature=request.headers.get("X-Signature", ""),
            body=await request.body(),
            now=signing.utc_now(),
            window_seconds=settings.device_signature_window_seconds,
            nonce_ttl_seconds=settings.device_nonce_ttl_seconds,
        )
    except SignatureError as exc:
        # The device row does not exist yet, so the audit target stays empty.
        await reject_signature_failure(
            session,
            user_id=user.id,
            target_device_id=None,
            ip=ip,
            error=exc,
        )

    key = (
        idempotency_key
        if idempotency_key and len(idempotency_key) <= _MAX_IDEMPOTENCY_KEY
        else None
    )
    device, created = await device_service.register_device(
        session,
        redis,
        settings,
        user=user,
        device_id=body.device_id,
        name=body.name,
        public_key=body.public_key,
        platform=body.platform,
        app_version=body.app_version,
        fcm_token=body.fcm_token,
        idempotency_key=key,
        ip=ip,
    )
    if not created:
        response.status_code = status.HTTP_200_OK
    return _as_response(device)


@router.get("", response_model=DeviceListResponse)
async def list_devices(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> DeviceListResponse:
    """Every device owned by the current user."""
    found = await device_service.list_devices(session, user)
    return DeviceListResponse(devices=[_as_response(device) for device in found])


@router.patch("/{device_id}", response_model=DeviceResponse)
async def patch(
    device_id: uuid.UUID,
    body: DeviceUpdateRequest,
    _: Device = Depends(require_device),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> DeviceResponse:
    """Rename a device or update fcm_token/app_version. Signed and owner only."""
    target = await device_service.get_owned_device(session, user, device_id)
    if target is None:
        raise ApiError(404, "device_not_found", "Device not found.")
    await device_service.patch_device(
        session,
        target,
        name=body.name if "name" in body.model_fields_set else None,
        fcm_token=body.fcm_token if "fcm_token" in body.model_fields_set else device_service.UNSET,
        app_version=body.app_version if "app_version" in body.model_fields_set else None,
    )
    return _as_response(target)


@router.delete("/{device_id}", response_model=DeviceResponse)
async def revoke(
    device_id: uuid.UUID,
    request: Request,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> DeviceResponse:
    """Revoke a device (owner only) and invalidate every refresh token issued for it."""
    target = await device_service.get_owned_device(session, user, device_id)
    if target is None:
        raise ApiError(404, "device_not_found", "Device not found.")
    await device_service.revoke_device(session, target, ip=client_ip(request))
    return _as_response(target)
