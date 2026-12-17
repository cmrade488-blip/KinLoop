"""Signup: one indistinguishable answer for new and existing accounts."""

from sqlalchemy import func, select
from support import (
    OTHER_PASSWORD,
    PASSWORD,
    login,
    signup,
    signup_and_verify,
    verify,
)

from app.models import User


async def test_signup_is_identical_for_new_and_existing_email(client, db, sender) -> None:
    first = await signup(client, "alice@example.com")
    second = await signup(
        client,
        "alice@example.com",
        password=OTHER_PASSWORD,
        display_name="Someone Else",
    )

    assert first.status_code == 202
    assert second.status_code == 202
    assert first.json() == second.json() == {"status": "pending_verification"}
    assert first.headers["content-type"] == second.headers["content-type"]

    count = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    assert count == 1, "re-signup must not create a second account"


async def test_signup_rejects_weak_passwords(client) -> None:
    for password in ("short", " " * 12, "", "123456789"):
        response = await signup(client, "bob@example.com", password=password)
        assert response.status_code == 422, password
        assert response.json()["error"]["code"] == "validation_error"


async def test_signup_never_stores_blank_display_name(client) -> None:
    response = await signup(client, "bob@example.com", display_name="   ")
    assert response.status_code == 422


async def test_signup_rotates_the_code_and_kills_the_previous_one(client, sender) -> None:
    await signup(client, "alice@example.com")
    first_code = sender.last_code()
    await signup(client, "alice@example.com")
    second_code = sender.last_code()

    assert first_code != second_code
    # The superseded code is dead even though it was correct when it was issued.
    assert (await verify(client, "alice@example.com", first_code)).status_code == 400
    assert (await verify(client, "alice@example.com", second_code)).status_code == 200


async def test_signup_leaves_a_verified_account_alone(client, db, sender) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    messages_before = len(sender.messages)

    response = await signup(
        client,
        "alice@example.com",
        password=OTHER_PASSWORD,
        display_name="Not Alice",
    )

    assert response.status_code == 202
    assert len(sender.messages) == messages_before, "verified accounts get no new code"
    # The original credentials still work: signup never rewrites a verified account.
    assert (await login(client, "alice@example.com")).status_code == 200
    assert (await login(client, "alice@example.com", password=OTHER_PASSWORD)).status_code == 401


async def test_signup_sends_exactly_one_code_per_attempt(client, sender) -> None:
    await signup(client, "alice@example.com")
    assert len(sender.messages) == 1
    assert sender.messages[0].to == "alice@example.com"
    assert len(sender.codes()) == 1
    assert PASSWORD not in sender.messages[0].body
