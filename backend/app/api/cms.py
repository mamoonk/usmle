import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.courseware import (
    ArticleCreate,
    ArticleUpdate,
    ArticleResponse,
    ArticleSectionResponse,
    ArticleImageResponse,
    ArticleSummary,
)
from app.services.cms_service import CmsService
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole

router = APIRouter(prefix="/cms", tags=["cms"])


async def verify_admin(user: User = Depends(get_current_active_user)) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user


@router.post("/articles", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_article(
    data: ArticleCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(verify_admin),
):
    service = CmsService(db)
    try:
        article = await service.create_article(user.id, data)
        return ArticleResponse(
            id=article.id, title=article.title, topic=article.topic.value,
            discipline=article.discipline, exam=article.exam,
            content=article.content, summary=article.summary,
            is_published=article.is_published, version=article.version,
            author_id=article.author_id,
            updated_at=article.updated_at, created_at=article.created_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/articles/{article_id}", response_model=ArticleResponse)
async def update_article(
    article_id: uuid.UUID,
    data: ArticleUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(verify_admin),
):
    service = CmsService(db)
    try:
        article = await service.update_article(article_id, data)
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
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/articles/{article_id}/publish", response_model=ArticleResponse)
async def publish_article(
    article_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(verify_admin),
):
    service = CmsService(db)
    try:
        article = await service.publish_article(article_id)
        return ArticleResponse(
            id=article.id, title=article.title, topic=article.topic.value,
            discipline=article.discipline, exam=article.exam,
            content=article.content, summary=article.summary,
            is_published=article.is_published, version=article.version,
            author_id=article.author_id,
            updated_at=article.updated_at, created_at=article.created_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/articles/{article_id}/versions", response_model=dict)
async def get_version_history(
    article_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(verify_admin),
):
    service = CmsService(db)
    try:
        version = await service.get_version_history(article_id)
        return {"article_id": str(article_id), "current_version": version}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/articles/{article_id}/rollback/{version}", response_model=ArticleResponse)
async def rollback_article(
    article_id: uuid.UUID,
    version: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(verify_admin),
):
    service = CmsService(db)
    try:
        article = await service.rollback(article_id, version)
        return ArticleResponse(
            id=article.id, title=article.title, topic=article.topic.value,
            discipline=article.discipline, exam=article.exam,
            content=article.content, summary=article.summary,
            is_published=article.is_published, version=article.version,
            author_id=article.author_id,
            updated_at=article.updated_at, created_at=article.created_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
