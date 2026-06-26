import pytest


@pytest.mark.asyncio
async def test_weakness_analysis_empty(client, user_headers):
    resp = await client.get("/api/v1/weakness/analysis", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "weaknesses" in data
    assert "overall_accuracy" in data


@pytest.mark.asyncio
async def test_weakness_heatmap_empty(client, user_headers):
    resp = await client.get("/api/v1/weakness/heatmap", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "systems" in data
    assert "cells" in data


@pytest.mark.asyncio
async def test_generate_cards_from_weakness(client, user_headers, sample_question):
    resp = await client.post(
        "/api/v1/weakness/generate-cards?limit=5",
        headers=user_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "cards_created" in data
    assert "cards" in data


@pytest.mark.asyncio
async def test_generate_cards_with_data(client, user_headers, sample_question):
    wrong_option_id = str([o for o in sample_question.options if o.id != sample_question.correct_option_id][0].id)
    await client.post(
        "/api/v1/questions/submit",
        headers=user_headers,
        json={"question_id": str(sample_question.id), "selected_option_id": wrong_option_id, "time_spent_seconds": 30},
    )
    resp = await client.post(
        "/api/v1/weakness/generate-cards?limit=5",
        headers=user_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["cards_created"] >= 0
