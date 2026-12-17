"""Device registration: proof of possession and idempotency."""

import uuid

from sqlalchemy import func, select
from support import (
    DeviceIdentity,
    device_body,
    json_bytes,
    post_device,
    register_device,
    sign_headers,
    verified_login,
)

from app.models import AuditLog, Device


async def _token(client, sender, email: str = "alice@example.com") -> str:
    body = await verified_login(client, sender, email)
    return str(body["access_token"])


async def test_registration_with_valid_proof_creates_the_device(client, db, sender) -> None:
    token = await _token(client, sender)
    identity = DeviceIdentity()
    device_id = uuid.uuid4()

    response = await register_device(client, token, identity, device_id, name="Pixel 9")

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["id"] == str(device_id)
    assert body["name"] == "Pixel 9"
    assert body["public_key"] == identity.public_key
    assert body["revoked_at"] is None

    device = (await db.execute(select(Device).where(Device.id == device_id))).scalar_one()
    assert device.user_id is not None
    assert device.public_key == identity.public_key

    actions = (await db.execute(select(AuditLog.action))).scalars().all()
    assert list(actions) == ["device.register"]
    row = (await db.execute(select(AuditLog))).scalar_one()
    assert row.target_device_id == device_id
    assert row.ip is not None


async def test_registration_without_signature_headers_is_rejected(client, db, sender) -> None:
    token = await _token(client, sender)
    body = device_body(uuid.uuid4(), DeviceIdentity())

    response = await post_device(client, token, body, {})

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"
    assert (await db.execute(select(func.count()).select_from(Device))).scalar_one() == 0
    actions = (await db.execute(select(AuditLog.action))).scalars().all()
    assert list(actions) == ["device.sign_failed"]


async def test_registration_with_a_bad_signature_is_rejected(client, db, sender) -> None:
    token = await _token(client, sender)
    identity = DeviceIdentity()
    device_id = uuid.uuid4()
    body = device_body(device_id, identity)
    headers = sign_headers(
        identity, device_id, "POST", "/api/v1/devices", json_bytes(body), signature="AAAA"
    )

    response = await post_device(client, token, body, headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"
    assert (await db.execute(select(func.count()).select_from(Device))).scalar_one() == 0


async def test_registration_signed_by_the_wrong_key_is_rejected(client, db, sender) -> None:
    token = await _token(client, sender)
    body_key = DeviceIdentity()  # the key advertised in the body
    signer_key = DeviceIdentity()  # the key that actually signs
    device_id = uuid.uuid4()
    body = device_body(device_id, body_key)
    headers = sign_headers(signer_key, device_id, "POST", "/api/v1/devices", json_bytes(body))

    response = await post_device(client, token, body, headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"
    assert (await db.execute(select(func.count()).select_from(Device))).scalar_one() == 0


async def test_registration_rejects_a_device_id_header_that_disagrees(client, db, sender) -> None:
    token = await _token(client, sender)
    identity = DeviceIdentity()
    device_id = uuid.uuid4()
    body = device_body(device_id, identity)
    headers = sign_headers(identity, uuid.uuid4(), "POST", "/api/v1/devices", json_bytes(body))

    response = await post_device(client, token, body, headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_device_signature"
    assert (await db.execute(select(func.count()).select_from(Device))).scalar_one() == 0


async def test_registration_is_idempotent_with_the_same_idempotency_key(client, db, sender) -> None:
    token = await _token(client, sender)
    identity = DeviceIdentity()
    device_id = uuid.uuid4()

    first = await register_device(client, token, identity, device_id, idempotency_key="retry-1")
    second = await register_device(
        client, token, identity, device_id, name="Renamed", idempotency_key="retry-1"
    )

    assert first.status_code == 201, first.text
    assert second.status_code == 200, second.text
    assert first.json() == second.json(), "a retry must return the original device"
    count = (await db.execute(select(func.count()).select_from(Device))).scalar_one()
    assert count == 1


async def test_registration_is_idempotent_without_the_header(client, db, sender) -> None:
    token = await _token(client, sender)
    identity = DeviceIdentity()
    device_id = uuid.uuid4()

    first = await register_device(client, token, identity, device_id)
    second = await register_device(client, token, identity, device_id)

    assert first.status_code == 201
    assert second.status_code == 200
    count = (await db.execute(select(func.count()).select_from(Device))).scalar_one()
    assert count == 1
    actions = (await db.execute(select(AuditLog.action))).scalars().all()
    assert list(actions) == ["device.register"], "a retry must not double-audit"


async def test_conflicting_device_id_returns_409(client, sender) -> None:
    token = await _token(client, sender)
    device_id = uuid.uuid4()
    await register_device(client, token, DeviceIdentity(), device_id)

    # Same device id, different public key.
    response = await register_device(client, token, DeviceIdentity(), device_id)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "device_conflict"


async def test_conflicting_owner_returns_409(client, sender) -> None:
    alice_token = await _token(client, sender, "alice@example.com")
    device_id = uuid.uuid4()
    await register_device(client, alice_token, DeviceIdentity(), device_id)

    bob_token = await _token(client, sender, "bob@example.com")
    response = await register_device(client, bob_token, DeviceIdentity(), device_id)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "device_conflict"


async def test_public_key_must_be_unique_across_devices(client, sender) -> None:
    alice_token = await _token(client, sender, "alice@example.com")
    identity = DeviceIdentity()
    await register_device(client, alice_token, identity, uuid.uuid4())

    bob_token = await _token(client, sender, "bob@example.com")
    response = await register_device(client, bob_token, identity, uuid.uuid4())

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "device_conflict"
