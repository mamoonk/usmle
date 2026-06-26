import pytest


@pytest.mark.asyncio
async def test_beta_apply(client):
    resp = await client.post(
        "/api/v1/beta/apply",
        json={
            "name": "Beta Tester",
            "email": "beta@test.com",
            "school": "Med School",
            "year": "2027",
            "target_exam": "step_1",
            "test_date": "2027-06-01",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "beta@test.com"


@pytest.mark.asyncio
async def test_beta_apply_duplicate(client):
    await client.post(
        "/api/v1/beta/apply",
        json={
            "name": "Dup", "email": "dup@test.com",
            "school": "X", "year": "2027",
            "target_exam": "step_1", "test_date": "2027-06-01",
        },
    )
    resp = await client.post(
        "/api/v1/beta/apply",
        json={
            "name": "Dup2", "email": "dup@test.com",
            "school": "X", "year": "2027",
            "target_exam": "step_1", "test_date": "2027-06-01",
        },
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_beta_status(client):
    await client.post(
        "/api/v1/beta/apply",
        json={
            "name": "Status Tester", "email": "status@test.com",
            "school": "Y", "year": "2027",
            "target_exam": "step_2_ck", "test_date": "2027-07-01",
        },
    )
    resp = await client.get("/api/v1/beta/status/status@test.com")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "pending"
    assert data["email"] == "status@test.com"


@pytest.mark.asyncio
async def test_beta_status_not_found(client):
    resp = await client.get("/api/v1/beta/status/nobody@test.com")
    assert resp.status_code == 404
