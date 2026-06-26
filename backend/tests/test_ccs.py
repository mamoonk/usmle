import pytest


@pytest.mark.asyncio
async def test_list_ccs_cases(client, user_headers):
    resp = await client.get("/api/v1/ccs/cases", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_ccs_case_not_found(client, user_headers):
    resp = await client.get(
        "/api/v1/ccs/cases/00000000-0000-0000-0000-000000000000",
        headers=user_headers,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_start_session_case_not_found(client, user_headers):
    resp = await client.post(
        "/api/v1/ccs/sessions",
        headers=user_headers,
        json={"case_id": "00000000-0000-0000-0000-000000000000"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_session_not_found(client, user_headers):
    resp = await client.get(
        "/api/v1/ccs/sessions/00000000-0000-0000-0000-000000000000",
        headers=user_headers,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_complete_session_not_found(client, user_headers):
    resp = await client.post(
        "/api/v1/ccs/sessions/00000000-0000-0000-0000-000000000000/complete",
        headers=user_headers,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_full_ccs_flow(client, user_headers):
    cases = await client.get("/api/v1/ccs/cases", headers=user_headers)
    case_list = cases.json().get("items", [])
    if not case_list:
        return
    case_id = case_list[0]["id"]
    case_detail = await client.get(f"/api/v1/ccs/cases/{case_id}", headers=user_headers)
    assert case_detail.status_code == 200
    session = await client.post(
        "/api/v1/ccs/sessions",
        headers=user_headers,
        json={"case_id": case_id},
    )
    assert session.status_code == 200
    session_id = session.json()["id"]
    get_sesh = await client.get(f"/api/v1/ccs/sessions/{session_id}", headers=user_headers)
    assert get_sesh.status_code == 200
    act = await client.post(
        f"/api/v1/ccs/sessions/{session_id}/actions",
        headers=user_headers,
        json={"action_type": "order", "action_text": "CBC"},
    )
    assert act.status_code == 200
    done = await client.post(
        f"/api/v1/ccs/sessions/{session_id}/complete",
        headers=user_headers,
    )
    assert done.status_code == 200
    data = done.json()
    assert "final_score" in data
    assert "status" in data
