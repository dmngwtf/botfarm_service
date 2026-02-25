import pytest


@pytest.mark.asyncio
async def test_register_login(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "user1@test.com", "password": "pass1234"},
    )
    assert resp.status_code in (201, 400)

    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "user1@test.com", "password": "pass1234"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    payload = {"email": "dup@test.com", "password": "pass1234"}
    r1 = await client.post("/api/v1/auth/register", json=payload)
    assert r1.status_code == 201
    r2 = await client.post("/api/v1/auth/register", json=payload)
    assert r2.status_code == 400


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "wrong@test.com", "password": "correctpass1"},
    )
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "wrong@test.com", "password": "wrongpassword"},
    )
    assert resp.status_code == 401
