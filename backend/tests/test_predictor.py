import pytest


@pytest.mark.asyncio
async def test_predictor_insufficient_data(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "P User", "email": "p@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.get("/api/v1/predictor/readiness", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["has_data"] is False
    assert data["total_attempts"] == 0


@pytest.mark.asyncio
async def test_score_validation(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "P2 User", "email": "p2@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.post(
        "/api/v1/predictor/validate",
        headers=headers,
        json={"exam": "step1", "score": 220, "date_taken": "2026-06-01"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["detail"] == "Score recorded for validation"


@pytest.mark.asyncio
async def test_score_validation_invalid_date(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "P3 User", "email": "p3@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.post(
        "/api/v1/predictor/validate",
        headers=headers,
        json={"exam": "step1", "score": 220, "date_taken": "invalid-date"},
    )
    assert response.status_code == 400
