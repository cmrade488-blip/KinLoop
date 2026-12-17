"""Login: one generic failure for every rejection, tokens that actually work."""

from datetime import UTC, datetime

from sqlalchemy import select, update
from support import (
    login,
    me,
    signup,
    signup_and_verify,
    verify,
)

from app.models import User
from app.services.tokens import create_access_token


async def test_login_failures_are_indistinguishable(client, db, sender) -> None:
    await signup(client, "alice@example.com")
    unverified = await login(client, "alice@example.com")

    await verify(client, "alice@example.com", sender.last_code())
    wrong_password = await login(
        client, "alice@example.com", password="not-the-password1"  # noqa: S106
    )
    unknown_email = await login(client, "nobody@example.com")

    await db.execute(update(User).values(disabled_at=datetime.now(UTC)))
    await db.commit()
    disabled = await login(client, "alice@example.com")

    responses = [unverified, wrong_password, unknown_email, disabled]
    assert {response.status_code for response in responses} == {401}
    bodies = [response.json() for response in responses]
    assert all(body == bodies[0] for body in bodies)
    assert bodies[0] == {
        "error": {"code": "invalid_credentials", "message": "Invalid email or password."}
    }


async def test_login_returns_working_tokens(client, db, sender, settings) -> None:
    await signup_and_verify(client, sender, "alice@example.com")

    response = await login(client, "alice@example.com")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"access_token", "refresh_token", "expires_in", "token_type"}
    assert body["token_type"] == "bearer"  # noqa: S105
    assert body["expires_in"] == settings.access_token_minutes * 60

    profile = await me(client, body["access_token"])
    assert profile.status_code == 200
    assert profile.json()["email"] == "alice@example.com"
    assert "password" not in profile.text


async def test_me_requires_a_bearer_token(client, sender) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    body = (await login(client, "alice@example.com")).json()

    missing = await client.get("/api/v1/users/me")
    garbage = await me(client, "not-a-jwt")
    wrong_scheme = await client.get(
        "/api/v1/users/me", headers={"Authorization": f"Token {body['access_token']}"}
    )

    for response in (missing, garbage, wrong_scheme):
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"


async def test_expired_access_token_is_rejected(client, db, sender, settings) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    user = (await db.execute(select(User).where(User.email == "alice@example.com"))).scalar_one()
    user_id = user.id

    expired = create_access_token(user_id, settings, expires_minutes=-1)

    response = await me(client, expired)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    assert response.headers["WWW-Authenticate"] == "Bearer"


async def test_access_token_for_another_user_still_loads_that_user(client, db, sender) -> None:
    # Sanity check that the subject claim is what drives /users/me.
    await signup_and_verify(client, sender, "alice@example.com")
    await signup_and_verify(client, sender, "bob@example.com")
    body = (await login(client, "bob@example.com")).json()
    profile = await me(client, body["access_token"])
    assert profile.json()["email"] == "bob@example.com"
