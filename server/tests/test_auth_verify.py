"""Verification codes: correct code works, everything else looks the same."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from support import signup, verify, wrong_code_for

from app.models import EmailVerification, User


async def test_verify_succeeds_with_the_correct_code(client, db, sender) -> None:
    await signup(client, "alice@example.com")
    code = sender.last_code()

    response = await verify(client, "alice@example.com", code)

    assert response.status_code == 200
    assert response.json() == {"status": "verified"}
    user = (await db.execute(select(User).where(User.email == "alice@example.com"))).scalar_one()
    assert user.email_verified_at is not None


async def test_verify_fails_with_a_wrong_code(client, sender) -> None:
    await signup(client, "alice@example.com")
    code = sender.last_code()

    response = await verify(client, "alice@example.com", wrong_code_for(code))

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_code"
    assert response.json()["error"]["message"] == (
        "The verification code is invalid or has expired."
    )


async def test_verify_dies_after_five_attempts(client, db, sender, settings) -> None:
    await signup(client, "alice@example.com")
    code = sender.last_code()

    for attempt in range(settings.otp_max_attempts):
        response = await verify(client, "alice@example.com", wrong_code_for(code))
        assert response.status_code == 400, f"attempt {attempt}"

    # The code is spent: even the correct answer is refused now.
    assert (await verify(client, "alice@example.com", code)).status_code == 400
    attempts = (await db.execute(select(EmailVerification))).scalar_one().attempts
    assert attempts == settings.otp_max_attempts


async def test_verify_fails_after_expiry(client, db, sender) -> None:
    await signup(client, "alice@example.com")
    code = sender.last_code()

    await db.execute(
        update(EmailVerification).values(expires_at=datetime.now(UTC) - timedelta(minutes=1))
    )
    await db.commit()

    response = await verify(client, "alice@example.com", code)

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_code"


async def test_verify_error_is_identical_for_an_unknown_email(client, sender) -> None:
    await signup(client, "alice@example.com")
    code = sender.last_code()
    wrong = wrong_code_for(code)

    known_account = await verify(client, "alice@example.com", wrong)
    unknown_account = await verify(client, "nobody@example.com", wrong)

    assert known_account.status_code == unknown_account.status_code == 400
    assert known_account.json() == unknown_account.json()


async def test_verify_without_a_pending_code_fails(client, sender) -> None:
    await signup(client, "alice@example.com")
    code = sender.last_code()
    assert (await verify(client, "alice@example.com", code)).status_code == 200

    # Replaying the already-consumed code must not work.
    assert (await verify(client, "alice@example.com", code)).status_code == 400
