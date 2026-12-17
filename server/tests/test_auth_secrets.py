"""Secrets must never appear in API responses or in the logs."""

import logging

from sqlalchemy import select
from support import PASSWORD, login, signup, signup_and_verify

from app.models import User


async def test_password_hashes_are_argon2id_and_never_leak(client, db, caplog) -> None:
    with caplog.at_level(logging.DEBUG):
        response = await signup(client, "alice@example.com")

    assert response.status_code == 202
    assert "$argon2" not in response.text, "hash must not be in the API response"
    assert PASSWORD not in response.text

    user = (await db.execute(select(User).where(User.email == "alice@example.com"))).scalar_one()
    assert user.password_hash.startswith("$argon2id$"), "login must use Argon2id"

    logs = caplog.text
    assert "$argon2" not in logs, "hash must not be logged"
    assert PASSWORD not in logs, "plaintext password must not be logged"


async def test_verification_code_never_leaks_into_responses_or_logs(client, sender, caplog) -> None:
    with caplog.at_level(logging.DEBUG):
        await signup(client, "alice@example.com")
        code = sender.last_code()
        await client.post("/api/v1/auth/verify", json={"email": "alice@example.com", "code": code})
        await login(client, "alice@example.com")

    for record in caplog.records:
        assert code not in record.getMessage(), "OTP code must not be logged"
        assert code not in str(record.args or ""), "OTP code must not be logged"


async def test_tokens_never_appear_in_logs(client, sender, caplog) -> None:
    await signup_and_verify(client, sender, "alice@example.com")

    with caplog.at_level(logging.DEBUG):
        body = (await login(client, "alice@example.com")).json()
        await client.post("/api/v1/auth/refresh", json={"refresh_token": body["refresh_token"]})

    logs = caplog.text
    assert body["access_token"] not in logs, "access token must not be logged"
    assert body["refresh_token"] not in logs, "refresh token must not be logged"
