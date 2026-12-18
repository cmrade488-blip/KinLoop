"""Helpers shared by the auth and device tests: keys, signatures, request shortcuts."""

import base64
import json
import re
import secrets
import time
import uuid
from typing import Any

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from app.services.email import OutgoingEmail
from app.services.signing import canonical_string

# Test fixture credentials, not real secrets.
PASSWORD = "correct-horse-battery-staple"  # noqa: S105
OTHER_PASSWORD = "a-completely-different-passphrase"  # noqa: S105
CODE_PATTERN = re.compile(r"verification code is (\d{6})")


class DeviceIdentity:
    """A throwaway ECDSA P-256 key pair, standing in for the Android Keystore."""

    def __init__(self) -> None:
        self.private_key = ec.generate_private_key(ec.SECP256R1())
        self.public_key = base64.b64encode(
            self.private_key.public_key().public_bytes(
                serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
            )
        ).decode()

    def sign(self, method: str, path: str, timestamp: str, nonce: str, body: bytes) -> str:
        message = canonical_string(method, path, timestamp, nonce, body)
        signature = self.private_key.sign(message, ec.ECDSA(hashes.SHA256()))
        return base64.b64encode(signature).decode()


def sign_headers(
    identity: DeviceIdentity,
    device_id: uuid.UUID | str,
    method: str,
    path: str,
    signed_body: bytes,
    *,
    timestamp: str | None = None,
    nonce: str | None = None,
    signature: str | None = None,
) -> dict[str, str]:
    """Build X-Device-Id/X-Timestamp/X-Nonce/X-Signature for `signed_body`."""
    ts = str(int(time.time())) if timestamp is None else timestamp
    n = (
        base64.urlsafe_b64encode(secrets.token_bytes(16)).decode().rstrip("=")
        if nonce is None
        else nonce
    )
    sig = signature if signature is not None else identity.sign(method, path, ts, n, signed_body)
    return {
        "X-Device-Id": str(device_id),
        "X-Timestamp": ts,
        "X-Nonce": n,
        "X-Signature": sig,
    }


def json_bytes(payload: Any) -> bytes:
    """Exactly the bytes httpx sends for `json=payload`."""
    return json.dumps(payload).encode()


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


class RecordingSender:
    """Stands in for the configured email backend and keeps every message."""

    def __init__(self) -> None:
        self.messages: list[OutgoingEmail] = []

    async def send(self, message: OutgoingEmail) -> None:
        self.messages.append(message)

    def codes(self) -> list[str]:
        found: list[str] = []
        for message in self.messages:
            match = CODE_PATTERN.search(message.body)
            if match is not None:
                found.append(match.group(1))
        return found

    def last_code(self) -> str:
        codes = self.codes()
        assert codes, "no verification code was sent"
        return codes[-1]


def wrong_code_for(code: str) -> str:
    """A6-digit code that is definitely not the real one."""
    return "000000" if code != "000000" else "111111"


async def signup(
    client: httpx.AsyncClient,
    email: str,
    *,
    password: str = PASSWORD,
    display_name: str = "Test User",
) -> httpx.Response:
    return await client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": password, "display_name": display_name},
    )


async def verify(client: httpx.AsyncClient, email: str, code: str) -> httpx.Response:
    return await client.post("/api/v1/auth/verify", json={"email": email, "code": code})


async def login(
    client: httpx.AsyncClient,
    email: str,
    *,
    password: str = PASSWORD,
    device_id: uuid.UUID | None = None,
) -> httpx.Response:
    payload: dict[str, Any] = {"email": email, "password": password}
    if device_id is not None:
        payload["device_id"] = str(device_id)
    return await client.post("/api/v1/auth/login", json=payload)


async def refresh(client: httpx.AsyncClient, refresh_token: str) -> httpx.Response:
    return await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})


async def logout(client: httpx.AsyncClient, refresh_token: str) -> httpx.Response:
    return await client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})


async def me(client: httpx.AsyncClient, access_token: str) -> httpx.Response:
    return await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {access_token}"})


async def signup_and_verify(
    client: httpx.AsyncClient,
    sender: RecordingSender,
    email: str,
    *,
    password: str = PASSWORD,
) -> None:
    response = await signup(client, email, password=password)
    assert response.status_code == 202, response.text
    response = await verify(client, email, sender.last_code())
    assert response.status_code == 200, response.text


# --- Devices (M1 slice 2) -----------------------------------------------------------


def device_body(
    device_id: uuid.UUID,
    identity: DeviceIdentity,
    *,
    name: str = "Pixel 9",
    platform: str = "android",
    app_version: str = "1.0.0",
    fcm_token: str | None = None,
) -> dict[str, Any]:
    return {
        "device_id": str(device_id),
        "name": name,
        "public_key": identity.public_key,
        "platform": platform,
        "app_version": app_version,
        "fcm_token": fcm_token,
    }


async def post_device(
    client: httpx.AsyncClient,
    token: str,
    body: dict[str, Any],
    headers: dict[str, str],
    *,
    content: bytes | None = None,
    idempotency_key: str | None = None,
) -> httpx.Response:
    all_headers = auth_headers(token) | {"Content-Type": "application/json"} | headers
    if idempotency_key is not None:
        all_headers["Idempotency-Key"] = idempotency_key
    payload = json_bytes(body) if content is None else content
    return await client.post("/api/v1/devices", content=payload, headers=all_headers)


async def register_device(
    client: httpx.AsyncClient,
    token: str,
    identity: DeviceIdentity,
    device_id: uuid.UUID,
    *,
    idempotency_key: str | None = None,
    **body_kwargs: Any,
) -> httpx.Response:
    """Register with a correctly built proof-of-possession signature."""
    body = device_body(device_id, identity, **body_kwargs)
    headers = sign_headers(identity, device_id, "POST", "/api/v1/devices", json_bytes(body))
    return await post_device(client, token, body, headers, idempotency_key=idempotency_key)


async def signed_patch(
    client: httpx.AsyncClient,
    token: str,
    identity: DeviceIdentity,
    device_id: uuid.UUID,
    patch: dict[str, Any],
    *,
    path: str | None = None,
    sign_path: str | None = None,
    sign_body: bytes | None = None,
    send_body: bytes | None = None,
    timestamp: str | None = None,
    nonce: str | None = None,
    signature: str | None = None,
) -> httpx.Response:
    """PATCH /devices/{id} with a signature; the sign/send sides can diverge for tamper tests."""
    target = path or f"/api/v1/devices/{device_id}"
    signed_over = json_bytes(patch) if sign_body is None else sign_body
    sent = json_bytes(patch) if send_body is None else send_body
    headers = sign_headers(
        identity,
        device_id,
        "PATCH",
        sign_path or target,
        signed_over,
        timestamp=timestamp,
        nonce=nonce,
        signature=signature,
    )
    return await client.patch(
        target,
        content=sent,
        headers=auth_headers(token) | {"Content-Type": "application/json"} | headers,
    )


async def delete_device(
    client: httpx.AsyncClient, token: str, device_id: uuid.UUID
) -> httpx.Response:
    return await client.delete(f"/api/v1/devices/{device_id}", headers=auth_headers(token))


async def list_devices(client: httpx.AsyncClient, token: str) -> httpx.Response:
    return await client.get("/api/v1/devices", headers=auth_headers(token))


async def verified_login(
    client: httpx.AsyncClient,
    sender: RecordingSender,
    email: str = "alice@example.com",
    *,
    device_id: uuid.UUID | None = None,
) -> dict[str, Any]:
    """Sign up, verify and log in; returns the token body."""
    await signup_and_verify(client, sender, email)
    response = await login(client, email, device_id=device_id)
    assert response.status_code == 200, response.text
    return response.json()
