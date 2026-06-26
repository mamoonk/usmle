import pytest


@pytest.mark.asyncio
async def test_list_due_cards(client, user_headers):
    resp = await client.get("/api/v1/cards/due", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_card(client, user_headers, sample_question):
    resp = await client.post(
        "/api/v1/cards",
        headers=user_headers,
        json={
            "question_id": str(sample_question.id),
            "source_type": "question",
            "front_content": "What is first-line for hypertension?",
            "back_content": "ACE Inhibitor",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["front_content"] == "What is first-line for hypertension?"
    assert data["back_content"] == "ACE Inhibitor"
    assert "id" in data


@pytest.mark.asyncio
async def test_review_card(client, user_headers, sample_question):
    create = await client.post(
        "/api/v1/cards",
        headers=user_headers,
        json={
            "question_id": str(sample_question.id),
            "source_type": "question",
            "front_content": "Q",
            "back_content": "A",
        },
    )
    card_id = create.json()["id"]
    resp = await client.post(
        f"/api/v1/cards/{card_id}/review",
        headers=user_headers,
        json={"rating": 3, "review_duration_ms": 5000},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["card_id"] == card_id
    assert data["rating"] == 3


@pytest.mark.asyncio
async def test_review_card_invalid_rating(client, user_headers, sample_question):
    create = await client.post(
        "/api/v1/cards",
        headers=user_headers,
        json={
            "question_id": str(sample_question.id),
            "source_type": "question",
            "front_content": "Q", "back_content": "A",
        },
    )
    card_id = create.json()["id"]
    resp = await client.post(
        f"/api/v1/cards/{card_id}/review",
        headers=user_headers,
        json={"rating": 5, "review_duration_ms": 1000},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_review_card_not_found(client, user_headers):
    resp = await client.post(
        "/api/v1/cards/00000000-0000-0000-0000-000000000000/review",
        headers=user_headers,
        json={"rating": 3, "review_duration_ms": 1000},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_card_stats(client, user_headers):
    resp = await client.get("/api/v1/cards/stats", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "total_cards" in data
    assert "cards_due_today" in data


@pytest.mark.asyncio
async def test_export_anki(client, user_headers):
    resp = await client.post("/api/v1/cards/export/anki", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "cards" in data


@pytest.mark.asyncio
async def test_import_anki(client, user_headers):
    resp = await client.post(
        "/api/v1/cards/import/anki",
        headers=user_headers,
        json={"cards": [{"front": "Q1", "back": "A1"}]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
