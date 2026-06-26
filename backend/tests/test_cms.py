import pytest


@pytest.mark.asyncio
async def test_cms_create_article(client, admin_headers):
    resp = await client.post(
        "/api/v1/cms/articles",
        headers=admin_headers,
        json={
            "title": "New Article",
            "topic": "cardiology",
            "content": "Full content here.",
            "summary": "A summary.",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "New Article"
    assert data["is_published"] is False


@pytest.mark.asyncio
async def test_cms_create_article_forbidden(client, user_headers):
    resp = await client.post(
        "/api/v1/cms/articles",
        headers=user_headers,
        json={
            "title": "Hack",
            "topic": "cardiology",
            "content": "X",
            "summary": "Y",
        },
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_cms_update_article(client, admin_headers):
    create = await client.post(
        "/api/v1/cms/articles",
        headers=admin_headers,
        json={"title": "Orig", "topic": "cardiology", "content": "C", "summary": "S"},
    )
    aid = create.json()["id"]
    resp = await client.put(
        f"/api/v1/cms/articles/{aid}",
        headers=admin_headers,
        json={"title": "Updated"},
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated"


@pytest.mark.asyncio
async def test_cms_update_article_forbidden(client, user_headers, sample_article):
    resp = await client.put(
        f"/api/v1/cms/articles/{sample_article.id}",
        headers=user_headers,
        json={"title": "Hacked"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_cms_publish_article(client, admin_headers):
    create = await client.post(
        "/api/v1/cms/articles",
        headers=admin_headers,
        json={"title": "Publish Me", "topic": "cardiology", "content": "C", "summary": "S"},
    )
    aid = create.json()["id"]
    resp = await client.post(f"/api/v1/cms/articles/{aid}/publish", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["is_published"] is True


@pytest.mark.asyncio
async def test_cms_version_history(client, admin_headers):
    create = await client.post(
        "/api/v1/cms/articles",
        headers=admin_headers,
        json={"title": "V1", "topic": "cardiology", "content": "C", "summary": "S"},
    )
    aid = create.json()["id"]
    resp = await client.get(f"/api/v1/cms/articles/{aid}/versions", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["current_version"] >= 1


@pytest.mark.asyncio
async def test_cms_rollback(client, admin_headers):
    create = await client.post(
        "/api/v1/cms/articles",
        headers=admin_headers,
        json={"title": "Rollback Me", "topic": "cardiology", "content": "V1", "summary": "S"},
    )
    aid = create.json()["id"]
    await client.put(
        f"/api/v1/cms/articles/{aid}",
        headers=admin_headers,
        json={"title": "V2"},
    )
    resp = await client.post(f"/api/v1/cms/articles/{aid}/rollback/1", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["version"] == 2


@pytest.mark.asyncio
async def test_cms_unauthorized(client):
    resp = await client.post(
        "/api/v1/cms/articles",
        json={"title": "No Auth", "topic": "cardiology", "content": "C", "summary": "S"},
    )
    assert resp.status_code == 403
