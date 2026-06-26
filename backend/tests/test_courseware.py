import pytest


@pytest.mark.asyncio
async def test_list_topics(client, user_headers, sample_article):
    resp = await client.get("/api/v1/courseware/topics", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    topics = [t["topic"] for t in data]
    assert "cardiology" in topics or any(t["article_count"] > 0 for t in data)


@pytest.mark.asyncio
async def test_list_articles(client, user_headers):
    resp = await client.get("/api/v1/courseware/articles", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_article(client, user_headers, sample_article):
    resp = await client.get(f"/api/v1/courseware/articles/{sample_article.id}", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Test Article"
    assert len(data["sections"]) >= 1


@pytest.mark.asyncio
async def test_get_article_not_found(client, user_headers):
    resp = await client.get(
        "/api/v1/courseware/articles/00000000-0000-0000-0000-000000000000",
        headers=user_headers,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_topic_summary(client, user_headers, sample_article):
    resp = await client.get("/api/v1/courseware/summary/cardiology", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_topic_summary_not_found(client, user_headers):
    resp = await client.get("/api/v1/courseware/summary/pulmonology", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_search(client, user_headers, sample_article):
    resp = await client.get("/api/v1/courseware/search?q=Test", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_search_empty_query(client, user_headers):
    resp = await client.get("/api/v1/courseware/search?q=", headers=user_headers)
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_articles_with_filters(client, user_headers, sample_article):
    resp = await client.get(
        "/api/v1/courseware/articles?topic=cardiology&limit=10&offset=0",
        headers=user_headers,
    )
    assert resp.status_code == 200
