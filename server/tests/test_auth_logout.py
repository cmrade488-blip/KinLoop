"""Logout revokes the entire refresh-token family."""

from support import login, logout, refresh, signup_and_verify


async def test_logout_invalidates_the_whole_family(client, sender) -> None:
    await signup_and_verify(client, sender, "alice@example.com")
    first = (await login(client, "alice@example.com")).json()
    second = (await refresh(client, first["refresh_token"])).json()

    response = await logout(client, second["refresh_token"])

    assert response.status_code == 200
    assert response.json() == {"status": "logged_out"}

    for token in (first["refresh_token"], second["refresh_token"]):
        assert (await refresh(client, token)).status_code == 401


async def test_logout_with_an_unknown_token_is_idempotent(client) -> None:
    response = await logout(client, "never-issued-token")
    assert response.status_code == 200
    assert response.json() == {"status": "logged_out"}
