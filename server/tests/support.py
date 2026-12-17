"""Helpers shared by the auth tests: a recording email sender and request shortcuts."""

import re

import httpx

from app.services.email import OutgoingEmail

# Test fixture credentials, not real secrets.
PASSWORD = "correct-horse-battery-staple"  # noqa: S105
OTHER_PASSWORD = "a-completely-different-passphrase"  # noqa: S105
CODE_PATTERN = re.compile(r"verification code is (\d{6})")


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
) -> httpx.Response:
    return await client.post("/api/v1/auth/login", json={"email": email, "password": password})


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
