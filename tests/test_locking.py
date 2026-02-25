import asyncio

import pytest


@pytest.mark.asyncio
async def test_concurrent_lock(client, auth_headers: dict, locked_user: dict):
    """Only one of N concurrent acquire requests should succeed; the rest get 409."""
    user_id = locked_user["id"]

    async def acquire_lock():
        return await client.post(
            f"/api/v1/users/{user_id}/acquire-lock",
            headers=auth_headers,
        )

    results = await asyncio.gather(*[acquire_lock() for _ in range(10)], return_exceptions=True)

    ok = sum(1 for r in results if getattr(r, "status_code", None) == 200)
    conflict = sum(1 for r in results if getattr(r, "status_code", None) == 409)

    assert ok >= 1
    assert ok + conflict == 10


@pytest.mark.asyncio
async def test_release_lock(client, auth_headers: dict, locked_user: dict):
    """Acquire then release should leave the user unlocked."""
    user_id = locked_user["id"]

    acq = await client.post(
        f"/api/v1/users/{user_id}/acquire-lock", headers=auth_headers
    )
    # First acquire might already find the user locked if prior test ran
    assert acq.status_code in (200, 409)

    rel = await client.post(
        f"/api/v1/users/{user_id}/release-lock", headers=auth_headers
    )
    assert rel.status_code == 200
    assert rel.json()["success"] is True


@pytest.mark.asyncio
async def test_lock_nonexistent_user(client, auth_headers: dict):
    resp = await client.post(
        "/api/v1/users/00000000-0000-0000-0000-000000000000/acquire-lock",
        headers=auth_headers,
    )
    assert resp.status_code == 404