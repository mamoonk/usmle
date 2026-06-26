import pytest


@pytest.mark.asyncio
async def test_list_plans(client):
    resp = await client.get("/api/v1/subscription/plans")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    tiers = [p["tier"] for p in data]
    assert "free" in tiers


@pytest.mark.asyncio
async def test_get_my_subscription(client, user_headers):
    resp = await client.get("/api/v1/subscription/my", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "tier" in data


@pytest.mark.asyncio
async def test_create_subscription(client, user_headers):
    resp = await client.post(
        "/api/v1/subscription/create",
        headers=user_headers,
        json={"tier": "step_1"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["tier"] == "step_1"


@pytest.mark.asyncio
async def test_create_subscription_invalid_tier(client, user_headers):
    resp = await client.post(
        "/api/v1/subscription/create",
        headers=user_headers,
        json={"tier": "invalid_tier"},
    )
    assert resp.status_code in (400, 422)


@pytest.mark.asyncio
async def test_cancel_subscription(client, user_headers):
    await client.post(
        "/api/v1/subscription/create",
        headers=user_headers,
        json={"tier": "step_1"},
    )
    resp = await client.post("/api/v1/subscription/cancel", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_active"] is False


@pytest.mark.asyncio
async def test_subscription_webhook(client):
    resp = await client.post(
        "/api/v1/subscription/webhook",
        json={"stripe_event_type": "invoice.paid", "stripe_data": {"id": "evt_123"}},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_check_feature_access(client, user_headers):
    resp = await client.get("/api/v1/subscription/features/ai_tutor", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "feature" in data
    assert "has_access" in data


@pytest.mark.asyncio
async def test_get_tier(client, user_headers):
    resp = await client.get("/api/v1/subscription/tier", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "tier" in data
