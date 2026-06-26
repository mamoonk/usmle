import pytest


@pytest.mark.asyncio
async def test_start_session(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "Pomo User", "email": "pomo@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.post(
        "/api/v1/study/pomodoro/start",
        headers=headers,
        json={"focus_minutes": 25, "break_minutes": 5},
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["focus_minutes"] == 25


@pytest.mark.asyncio
async def test_complete_pomodoro(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "Pomo2 User", "email": "pomo2@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # Start a session first
    start_resp = await client.post(
        "/api/v1/study/pomodoro/start",
        headers=headers,
        json={"focus_minutes": 25, "break_minutes": 5},
    )
    session_id = start_resp.json()["id"]

    # Complete a pomodoro
    response = await client.post(
        "/api/v1/study/pomodoro/complete",
        headers=headers,
        json={"session_id": session_id},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["completed_pomodoros"] >= 1


@pytest.mark.asyncio
async def test_get_stats(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "Pomo3 User", "email": "pomo3@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.get("/api/v1/study/pomodoro/stats", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "streak" in data
    assert "weekly" in data
