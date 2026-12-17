"""Signed device requests: timestamp window, nonce replay, tampering, revocation."""

import time
import uuid

from sqlalchemy import select
from support import (
    DeviceIdentity,
    delete_device,
    json_bytes,
    login,
    refresh,
    register_device,
    signed_patch,
    verified_login,
)

from app.models import AuditLog, Device, RefreshToken
from app.services.tokens import hash_refresh_token


async def _setup(client, sender):
    """A verified user with one registered device; returns (token, identity, device_id)."""
    body = await verified_login(client, sender)
    token = str(body["access_token"])
    identity = DeviceIdentity()
    device_id = uuid.uuid4()
    response = await register_device(client, token, identity, device_id)
    assert response.status_code == 201, response.text
    return token, identity, device_id


async def test_valid_signed_patch_is_accepted(client, db, sender) -> None:
    token, identity, device_id = await _setup(client, sender)

    response = await signed_patch(client, token, identity, device_id, {"name": "Renamed"})

    assert response.status_code == 200, response.text
    assert response.json()["name"] == "Renamed"

    device = (await db.execute(select(Device).where(Device.id == device_id))).scalar_one()
    assert device.name == "Renamed"
    assert device.last_seen_at is not None, "a signed request refreshes last_seen_at"


async def test_patch_without_signature_headers_is_rejected(client, db, sender) -> None:
    token, _, device_id = await _setup(client, sender)

    response = await client.patch(
        f"/api/v1/devices/{device_id}",
        content=json_bytes({"name": "Nope"}),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"
    device = (await db.execute(select(Device).where(Device.id == device_id))).scalar_one()
    assert device.name == "Pixel 9"
    actions = (await db.execute(select(AuditLog.action))).scalars().all()
    assert "device.sign_failed" in list(actions)


async def test_patch_with_a_bad_signature_is_rejected(client, sender) -> None:
    token, identity, device_id = await _setup(client, sender)

    response = await signed_patch(
        client, token, identity, device_id, {"name": "Forged"}, signature="AAAA"
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"


async def test_patch_with_a_tampered_body_is_rejected(client, sender) -> None:
    token, identity, device_id = await _setup(client, sender)
    signed_over = json_bytes({"name": "Signed name"})
    sent = json_bytes({"name": "Tampered name"})

    response = await signed_patch(
        client,
        token,
        identity,
        device_id,
        {"name": "Signed name"},
        sign_body=signed_over,
        send_body=sent,
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"


async def test_patch_with_a_tampered_path_is_rejected(client, sender) -> None:
    token, identity, device_id = await _setup(client, sender)
    victim_device = uuid.uuid4()

    response = await signed_patch(
        client,
        token,
        identity,
        device_id,
        {"name": "Anything"},
        sign_path=f"/api/v1/devices/{victim_device}",
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"


async def test_patch_with_a_stale_timestamp_is_rejected(client, sender) -> None:
    token, identity, device_id = await _setup(client, sender)

    response = await signed_patch(
        client, token, identity, device_id, {"name": "Old"}, timestamp="1000000000"
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"


async def test_patch_with_a_future_timestamp_is_rejected(client, sender) -> None:
    token, identity, device_id = await _setup(client, sender)
    future = str(int(time.time()) + 3600)

    response = await signed_patch(
        client, token, identity, device_id, {"name": "Future"}, timestamp=future
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"


async def test_replayed_nonce_is_rejected(client, sender) -> None:
    token, identity, device_id = await _setup(client, sender)
    nonce = "cmVwbGF5ZWQtbm9uY2UtMTYtYnl0ZXM"

    first = await signed_patch(client, token, identity, device_id, {"name": "First"}, nonce=nonce)
    replay = await signed_patch(
        client, token, identity, device_id, {"name": "Replayed"}, nonce=nonce
    )

    assert first.status_code == 200, first.text
    assert replay.status_code == 401
    assert replay.json()["error"]["code"] == "invalid_device_signature"


async def test_revoked_device_cannot_sign_requests(client, db, sender) -> None:
    token, identity, device_id = await _setup(client, sender)
    assert (await delete_device(client, token, device_id)).status_code == 200

    response = await signed_patch(client, token, identity, device_id, {"name": "Zombie"})

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "device_revoked"


async def test_revoking_a_device_invalidates_its_refresh_tokens(client, db, sender) -> None:
    body = await verified_login(client, sender)
    token = str(body["access_token"])
    identity = DeviceIdentity()
    device_id = uuid.uuid4()
    assert (await register_device(client, token, identity, device_id)).status_code == 201
    # Re-login so the refresh token is linked to this device.
    linked = await login(client, "alice@example.com", device_id=device_id)
    assert linked.status_code == 200
    refresh_token = linked.json()["refresh_token"]

    row = (
        await db.execute(select(RefreshToken).where(RefreshToken.device_id == device_id))
    ).scalar_one()
    assert row.token_hash == hash_refresh_token(refresh_token)

    assert (await delete_device(client, token, device_id)).status_code == 200

    response = await refresh(client, refresh_token)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_refresh_token"


async def test_revoke_is_audited(client, db, sender) -> None:
    token, _, device_id = await _setup(client, sender)
    await delete_device(client, token, device_id)

    rows = (await db.execute(select(AuditLog).order_by(AuditLog.at))).scalars().all()
    assert [row.action for row in rows] == ["device.register", "device.revoke"]
    assert rows[1].target_device_id == device_id


async def test_revoke_is_idempotent(client, db, sender) -> None:
    token, _, device_id = await _setup(client, sender)
    first = await delete_device(client, token, device_id)
    second = await delete_device(client, token, device_id)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["revoked_at"] == second.json()["revoked_at"]
    actions = (await db.execute(select(AuditLog.action))).scalars().all()
    assert list(actions) == ["device.register", "device.revoke"], "no double audit"
