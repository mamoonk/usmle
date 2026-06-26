import pytest


@pytest.mark.asyncio
async def test_list_questions(client):
    # Register and get tokens
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "Q User", "email": "q@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.get("/api/v1/questions", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_question_by_id(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "Q2 User", "email": "q2@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # List questions first
    list_resp = await client.get("/api/v1/questions?limit=1", headers=headers)
    questions = list_resp.json().get("items", [])

    if questions:
        qid = questions[0]["id"]
        response = await client.get(f"/api/v1/questions/{qid}", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "stem" in data
        assert "options" in data


@pytest.mark.asyncio
async def test_submit_answer(client):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": "Q3 User", "email": "q3@example.com", "password": "SecurePass123!"},
    )
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # List questions
    list_resp = await client.get("/api/v1/questions?limit=1", headers=headers)
    questions = list_resp.json().get("items", [])

    if questions:
        q = questions[0]
        option_id = q["options"][0]["id"]
        response = await client.post(
            "/api/v1/questions/submit",
            headers=headers,
            json={
                "question_id": q["id"],
                "selected_option_id": option_id,
                "time_spent_seconds": 30,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "is_correct" in data
        assert "correct_option_id" in data
