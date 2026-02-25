import pytest

USER = {
    "login": "testbot2@example.com",
    "password": "123456",
    "project_id": "123e4567-e89b-12d3-a456-426614174000",
    "env": "stage",
}


@pytest.mark.asyncio
async def test_create_user_requires_auth(client):
    resp = await client.post("/api/v1/users/", json=USER)
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_create_user_with_auth(client, auth_headers):
    resp = await client.post("/api/v1/users/", json=USER, headers=auth_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["login"] == USER["login"]
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body


@pytest.mark.asyncio
async def test_list_users_pagination(client, auth_headers):
    resp = await client.get("/api/v1/users/?skip=0&limit=10", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert "total" in body
    assert "items" in body
    assert isinstance(body["items"], list)
