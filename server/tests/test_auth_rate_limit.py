"""Rate limiting: 429 with Retry-After, keyed per IP and per email."""

from support import signup


async def test_signup_is_rate_limited_per_ip(client, settings) -> None:
    limit = settings.rate_limit_signup_ip
    assert limit > 0

    for index in range(limit):
        response = await signup(client, f"ip-user-{index}@example.com")
        assert response.status_code == 202, f"request {index} should still be allowed"

    blocked = await signup(client, "one-too-many@example.com")

    assert blocked.status_code == 429
    assert blocked.json() == {
        "error": {"code": "rate_limited", "message": "Too many requests. Please try again later."}
    }
    assert int(blocked.headers["Retry-After"]) >= 1


async def test_signup_is_rate_limited_per_email(client, settings) -> None:
    limit = settings.rate_limit_signup_email
    assert limit < settings.rate_limit_signup_ip, "email limit should bite before the IP limit"

    for attempt in range(limit):
        response = await signup(client, "repeat@example.com")
        assert response.status_code == 202, f"attempt {attempt} should still be allowed"

    blocked = await signup(client, "repeat@example.com")

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "rate_limited"
    assert int(blocked.headers["Retry-After"]) >= 1
