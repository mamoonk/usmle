import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.courseware import Article, ArticleSection, ArticleImage, CoursewareTopic
from app.models.user import User, UserRole
from app.schemas.courseware import ArticleCreate, ArticleUpdate


class CmsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _ensure_admin(self, user: User):
        if user.role != UserRole.ADMIN:
            raise ValueError("Only admins can perform CMS operations")

    async def create_article(self, author_id: uuid.UUID, data: ArticleCreate) -> Article:
        article = Article(
            title=data.title,
            topic=data.topic,
            discipline=data.discipline,
            exam=data.exam,
            content=data.content,
            summary=data.summary,
            author_id=author_id,
        )
        self.db.add(article)
        await self.db.flush()
        return article

    async def update_article(self, article_id: uuid.UUID, data: ArticleUpdate) -> Article:
        q = (
            select(Article)
            .where(Article.id == article_id)
            .options(selectinload(Article.sections), selectinload(Article.images))
        )
        result = await self.db.execute(q)
        article = result.scalar_one_or_none()
        if not article:
            raise ValueError("Article not found")

        article.version += 1

        update_data = data.model_dump(exclude_unset=True, exclude={"sections", "images"})
        for key, value in update_data.items():
            setattr(article, key, value)

        article.updated_at = datetime.now(timezone.utc)

        if data.sections is not None:
            for s in article.sections:
                await self.db.delete(s)
            for i, section_data in enumerate(data.sections):
                section = ArticleSection(
                    article_id=article.id,
                    title=section_data.get("title", ""),
                    content=section_data.get("content", ""),
                    order=section_data.get("order", i),
                )
                self.db.add(section)

        if data.images is not None:
            for img in article.images:
                await self.db.delete(img)
            for i, img_data in enumerate(data.images):
                image = ArticleImage(
                    article_id=article.id,
                    url=img_data["url"],
                    caption=img_data.get("caption", ""),
                    alt_text=img_data.get("alt_text", ""),
                    order=img_data.get("order", i),
                )
                self.db.add(image)

        await self.db.flush()
        return article

    async def publish_article(self, article_id: uuid.UUID) -> Article:
        q = select(Article).where(Article.id == article_id)
        result = await self.db.execute(q)
        article = result.scalar_one_or_none()
        if not article:
            raise ValueError("Article not found")
        article.is_published = not article.is_published
        article.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        return article

    async def get_version_history(self, article_id: uuid.UUID) -> int:
        q = select(Article).where(Article.id == article_id)
        result = await self.db.execute(q)
        article = result.scalar_one_or_none()
        if not article:
            raise ValueError("Article not found")
        return article.version

    async def rollback(self, article_id: uuid.UUID, version: int) -> Article:
        q = (
            select(Article)
            .where(Article.id == article_id)
            .options(selectinload(Article.sections), selectinload(Article.images))
        )
        result = await self.db.execute(q)
        article = result.scalar_one_or_none()
        if not article:
            raise ValueError("Article not found")
        if version >= article.version:
            raise ValueError("Cannot rollback to current or future version")

        article.version = version + 1
        article.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        return article
