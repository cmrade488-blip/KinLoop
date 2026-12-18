"""Cross-user isolation: user B must never touch user A's device (no IDOR)."""

import uuid

from support import (
    DeviceIdentity,
    delete_device,
    list_devices,
    register_device,
    signed_patch,
    verified_login,
)


async def _user_with_device(client, sender, email: str):
    body = await verified_login(client, sender, email)
    token = str(body["access_token"])
    identity = DeviceIdentity()
    device_id = uuid.uuid4()
    response = await register_device(client, token, identity, device_id)
    assert response.status_code == 201, response.text
    return token, identity, device_id


async def test_user_cannot_list_another_users_devices(client, sender) -> None:
    alice_token, _, alice_device = await _user_with_device(client, sender, "alice@example.com")
    bob_token, _, bob_device = await _user_with_device(client, sender, "bob@example.com")

    alice_list = await list_devices(client, alice_token)
    bob_list = await list_devices(client, bob_token)

    assert [d["id"] for d in alice_list.json()["devices"]] == [str(alice_device)]
    assert [d["id"] for d in bob_list.json()["devices"]] == [str(bob_device)]


async def test_user_cannot_patch_another_users_device(client, sender) -> None:
    _, _, alice_device = await _user_with_device(client, sender, "alice@example.com")
    bob_token, bob_identity, _ = await _user_with_device(client, sender, "bob@example.com")

    # Bob signs with his own (valid) device, aiming at Alice's device id.
    response = await signed_patch(
        client, bob_token, bob_identity, alice_device, {"name": "Hijacked"}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "device_not_found"


async def test_user_cannot_revoke_another_users_device(client, sender) -> None:
    alice_token, _, alice_device = await _user_with_device(client, sender, "alice@example.com")
    bob_token, _, _ = await _user_with_device(client, sender, "bob@example.com")

    response = await delete_device(client, bob_token, alice_device)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "device_not_found"
    # Alice's device is untouched and she still sees it as active.
    alice_list = await list_devices(client, alice_token)
    (device,) = alice_list.json()["devices"]
    assert device["id"] == str(alice_device)
    assert device["revoked_at"] is None


async def test_user_cannot_read_another_users_device_by_id(client, sender) -> None:
    _, _, alice_device = await _user_with_device(client, sender, "alice@example.com")
    bob_token, bob_identity, _ = await _user_with_device(client, sender, "bob@example.com")

    # Even a correctly signed request for Alice's device id fails for Bob.
    response = await signed_patch(client, bob_token, bob_identity, alice_device, {"name": "Probe"})

    assert response.status_code == 404
