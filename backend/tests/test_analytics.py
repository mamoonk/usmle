import pytest


@pytest.mark.asyncio
async def test_performance_trends(client, user_headers):
    resp = await client.get("/api/v1/analytics/trends", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "weekly_trends" in data
    assert "overall_accuracy" in data


@pytest.mark.asyncio
async def test_peer_comparison(client, user_headers):
    resp = await client.get("/api/v1/analytics/peer-comparison", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "exam" in data
    assert "comparisons" in data


@pytest.mark.asyncio
async def test_trends_with_data(client, user_headers, sample_question):
    wrong_id = str([o for o in sample_question.options if o.id != sample_question.correct_option_id][0].id)
    await client.post(
        "/api/v1/questions/submit",
        headers=user_headers,
        json={"question_id": str(sample_question.id), "selected_option_id": wrong_id, "time_spent_seconds": 30},
    )
    resp = await client.get("/api/v1/analytics/trends", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["total_questions_done"] >= 1
