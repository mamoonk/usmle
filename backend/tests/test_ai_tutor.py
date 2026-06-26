import pytest


@pytest.mark.asyncio
async def test_ai_explain(client, user_headers, sample_question):
    resp = await client.post(
        f"/api/v1/ai/explain/{sample_question.id}",
        headers=user_headers,
        json={"user_answer": "A"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "correct_answer" in data
    assert "confidence" in data


@pytest.mark.asyncio
async def test_ai_explain_no_answer(client, user_headers, sample_question):
    resp = await client.post(
        f"/api/v1/ai/explain/{sample_question.id}",
        headers=user_headers,
        json={},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_ai_query(client, user_headers):
    resp = await client.post(
        "/api/v1/ai/query",
        headers=user_headers,
        json={"query": "Explain the RAAS system"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "response" in data
    assert "citations" in data
    assert "confidence" in data


@pytest.mark.asyncio
async def test_ai_query_with_context(client, user_headers, sample_question):
    resp = await client.post(
        "/api/v1/ai/query",
        headers=user_headers,
        json={"query": "Explain", "context_question_ids": [str(sample_question.id)]},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_ai_summarize(client, user_headers):
    resp = await client.post(
        "/api/v1/ai/summarize",
        headers=user_headers,
        json={"topic": "hypertension", "system": "cardiology"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "summary" in data
    assert "key_points" in data


@pytest.mark.asyncio
async def test_ai_flag(client, user_headers):
    query_resp = await client.post(
        "/api/v1/ai/query",
        headers=user_headers,
        json={"query": "Explain the RAAS system"},
    )
    interaction_id = query_resp.json()["interaction_id"]
    resp = await client.post(
        "/api/v1/ai/flag",
        headers=user_headers,
        json={"response_id": interaction_id, "issue_type": "incorrect"},
    )
    assert resp.status_code == 200
    assert "flagged" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_ai_flag_not_found(client, user_headers):
    resp = await client.post(
        "/api/v1/ai/flag",
        headers=user_headers,
        json={"response_id": "00000000-0000-0000-0000-000000000000", "issue_type": "incorrect"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_ai_eval_metrics(client, user_headers):
    resp = await client.get("/api/v1/ai/eval/metrics", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "total_evaluations" in data


@pytest.mark.asyncio
async def test_ai_history(client, user_headers):
    resp = await client.get("/api/v1/ai/history", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "interactions" in data
