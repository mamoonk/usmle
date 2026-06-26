import uuid

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.courseware import (
    ArticleSummary,
    ArticleResponse,
    ArticleSectionResponse,
    ArticleImageResponse,
    CoursewareTopicResponse,
)
from app.services.courseware_service import CoursewareService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/courseware", tags=["courseware"])


@router.get("/topics", response_model=list[CoursewareTopicResponse])
async def list_topics(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CoursewareService(db)
    return await service.list_topics()


@router.get("/articles", response_model=dict)
async def list_articles(
    topic: str | None = Query(None),
    exam: str | None = Query(None),
    discipline: str | None = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CoursewareService(db)
    articles, total = await service.list_articles(
        topic=topic, exam=exam, discipline=discipline,
        limit=limit, offset=offset,
    )
    items = [
        ArticleSummary(
            id=a.id, title=a.title, topic=a.topic.value,
            discipline=a.discipline, exam=a.exam,
            summary=a.summary, is_published=a.is_published,
            version=a.version, author_id=a.author_id,
            updated_at=a.updated_at, created_at=a.created_at,
        )
        for a in articles
    ]
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/articles/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CoursewareService(db)
    article = await service.get_article(article_id)
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")

    return ArticleResponse(
        id=article.id, title=article.title, topic=article.topic.value,
        discipline=article.discipline, exam=article.exam,
        content=article.content, summary=article.summary,
        is_published=article.is_published, version=article.version,
        author_id=article.author_id,
        updated_at=article.updated_at, created_at=article.created_at,
        sections=[
            ArticleSectionResponse(
                id=s.id, title=s.title, content=s.content, order=s.order
            )
            for s in (article.sections or [])
        ],
        images=[
            ArticleImageResponse(
                id=img.id, url=img.url, caption=img.caption,
                alt_text=img.alt_text, order=img.order,
            )
            for img in (article.images or [])
        ],
    )


@router.get("/summary/{topic}", response_model=list[ArticleSummary])
async def get_topic_summary(
    topic: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CoursewareService(db)
    articles = await service.get_summary_for_topic(topic)
    return [
        ArticleSummary(
            id=a.id, title=a.title, topic=a.topic.value,
            discipline=a.discipline, exam=a.exam,
            summary=a.summary, is_published=a.is_published,
            version=a.version, author_id=a.author_id,
            updated_at=a.updated_at, created_at=a.created_at,
        )
        for a in articles
    ]


@router.get("/search", response_model=list[ArticleSummary])
async def search_articles(
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    service = CoursewareService(db)
    articles = await service.search_articles(q)
    return [
        ArticleSummary(
            id=a.id, title=a.title, topic=a.topic.value,
            discipline=a.discipline, exam=a.exam,
            summary=a.summary, is_published=a.is_published,
            version=a.version, author_id=a.author_id,
            updated_at=a.updated_at, created_at=a.created_at,
        )
        for a in articles
    ]
