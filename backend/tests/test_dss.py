import pytest


@pytest.mark.asyncio
async def test_get_plan_empty(client, user_headers):
    resp = await client.get("/api/v1/dss/plan", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json() is None


@pytest.mark.asyncio
async def test_generate_plan(client, user_headers):
    resp = await client.post(
        "/api/v1/dss/plan/generate",
        headers=user_headers,
        json={"weekly_hours": 20, "target_score": 240},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "days" in data
    assert data["total_hours"] == pytest.approx(20, abs=1)


@pytest.mark.asyncio
async def test_generate_plan_invalid_hours(client, user_headers):
    resp = await client.post(
        "/api/v1/dss/plan/generate",
        headers=user_headers,
        json={"weekly_hours": -1, "target_score": 240},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_hours"] == 0


@pytest.mark.asyncio
async def test_get_plan_after_generate(client, user_headers):
    await client.post(
        "/api/v1/dss/plan/generate",
        headers=user_headers,
        json={"weekly_hours": 15, "target_score": 230},
    )
    resp = await client.get("/api/v1/dss/plan", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data is not None
    assert "days" in data


@pytest.mark.asyncio
async def test_adjust_plan(client, user_headers):
    await client.post(
        "/api/v1/dss/plan/generate",
        headers=user_headers,
        json={"weekly_hours": 20},
    )
    resp = await client.post(
        "/api/v1/dss/plan/adjust",
        headers=user_headers,
        json={},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "days" in data


@pytest.mark.asyncio
async def test_adjust_plan_with_completed_hours(client, user_headers):
    await client.post(
        "/api/v1/dss/plan/generate",
        headers=user_headers,
        json={"weekly_hours": 20},
    )
    resp = await client.post(
        "/api/v1/dss/plan/adjust",
        headers=user_headers,
        json={"completed_hours": {"Monday": 2.0}},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_weekly_schedule(client, user_headers):
    resp = await client.get("/api/v1/dss/plan/weekly", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "days" in data
    assert "total_hours" in data
