"""Refresh rotation: one-time use, reuse detection kills the whole family."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import update
from support import login, refresh, signup_and_verify

from app.models import RefreshToken


async def test_refresh_rotates_and_newest_token_works(client, sender) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    first = (await login(client, "alice@example.com")).json()

    rotated = await refresh(client, first["refresh_token"])

    assert rotated.status_code == 200
    body = rotated.json()
    assert body["refresh_token"] != first["refresh_token"]
    assert set(body) == {"access_token", "refresh_token", "expires_in", "token_type"}
    assert (await refresh(client, body["refresh_token"])).status_code == 200


async def test_reusing_a_spent_token_revokes_the_whole_family(client, sender) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    first = (await login(client, "alice@example.com")).json()
    second = (await refresh(client, first["refresh_token"])).json()
    third = (await refresh(client, second["refresh_token"])).json()

    # The attacker replays the very first (already spent) token.
    replay = await refresh(client, first["refresh_token"])
    assert replay.status_code == 401
    assert replay.json()["error"]["code"] == "invalid_refresh_token"

    # Every token in the family is dead now, including the newest one.
    for token in (second["refresh_token"], third["refresh_token"], first["refresh_token"]):
        assert (await refresh(client, token)).status_code == 401

    # The access token issued before the theft is independent of the family;
    # a fresh login still works because the account itself is not revoked.
    assert (await login(client, "alice@example.com")).status_code == 200


async def test_refresh_rejects_unknown_and_malformed_tokens(client) -> None:
    for token in ("not-a-token", ""):
        response = await refresh(client, token)
        assert response.status_code in (401, 422)
        assert response.json()["error"]["code"] in (
            "invalid_refresh_token",
            "validation_error",
        )


async def test_expired_refresh_token_is_rejected(client, db, sender) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    first = (await login(client, "alice@example.com")).json()

    await db.execute(
        update(RefreshToken).values(expires_at=datetime.now(UTC) - timedelta(minutes=1))
    )
    await db.commit()

    response = await refresh(client, first["refresh_token"])
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_refresh_token"
