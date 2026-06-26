import pytest


@pytest.mark.asyncio
async def test_list_mnemonics_empty(client, user_headers):
    resp = await client.get("/api/v1/study/mnemonics", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_mnemonic(client, user_headers):
    resp = await client.post(
        "/api/v1/study/mnemonics",
        headers=user_headers,
        json={"title": "Heart Meds", "content": "ABCD", "system": "cardiology"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Heart Meds"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_mnemonic_with_drawing(client, user_headers):
    resp = await client.post(
        "/api/v1/study/mnemonics",
        headers=user_headers,
        json={
            "title": "Drawing", "content": "Sketch", "system": "neurology",
            "drawing_data": {"type": "path", "points": [1, 2, 3]},
        },
    )
    assert resp.status_code == 201
    assert resp.json()["title"] == "Drawing"


@pytest.mark.asyncio
async def test_update_mnemonic(client, user_headers):
    create = await client.post(
        "/api/v1/study/mnemonics",
        headers=user_headers,
        json={"title": "Old", "content": "Old content", "system": "cardiology"},
    )
    mid = create.json()["id"]
    resp = await client.put(
        f"/api/v1/study/mnemonics/{mid}",
        headers=user_headers,
        json={"title": "Updated"},
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated"


@pytest.mark.asyncio
async def test_delete_mnemonic(client, user_headers):
    create = await client.post(
        "/api/v1/study/mnemonics",
        headers=user_headers,
        json={"title": "Delete Me", "content": "Bye", "system": "pulmonology"},
    )
    mid = create.json()["id"]
    resp = await client.delete(f"/api/v1/study/mnemonics/{mid}", headers=user_headers)
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_list_mnemonics_after_create(client, user_headers):
    await client.post(
        "/api/v1/study/mnemonics",
        headers=user_headers,
        json={"title": "Visible", "content": "X", "system": "cardiology"},
    )
    resp = await client.get("/api/v1/study/mnemonics", headers=user_headers)
    assert len(resp.json()) >= 1
