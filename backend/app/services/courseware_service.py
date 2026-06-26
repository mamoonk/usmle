import uuid

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.courseware import Article, ArticleSection, ArticleImage, CoursewareTopic


class CoursewareService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_topics(self) -> list[dict]:
        topics = []
        for topic in CoursewareTopic:
            count_q = select(func.count(Article.id)).where(
                Article.topic == topic,
                Article.is_published == True,
            )
            count = await self.db.scalar(count_q)
            topics.append({
                "topic": topic.value,
                "label": topic.value.replace("_", " ").title(),
                "article_count": count or 0,
            })
        return topics

    async def list_articles(
        self,
        topic: str | None = None,
        exam: str | None = None,
        discipline: str | None = None,
        limit: int = 50,
        offset: int = 0,
        published_only: bool = True,
    ) -> tuple[list[Article], int]:
        q = select(Article)
        if published_only:
            q = q.where(Article.is_published == True)
        if topic:
            q = q.where(Article.topic == CoursewareTopic(topic))
        if exam:
            q = q.where(
                or_(Article.exam == exam, Article.exam == "all")
            )
        if discipline:
            q = q.where(Article.discipline == discipline)

        count_q = select(func.count()).select_from(q.subquery())
        total = await self.db.scalar(count_q)

        q = q.order_by(Article.updated_at.desc()).offset(offset).limit(limit)
        result = await self.db.execute(q)
        articles = list(result.scalars().all())
        return articles, total or 0

    async def get_article(self, article_id: uuid.UUID) -> Article | None:
        q = (
            select(Article)
            .where(Article.id == article_id)
            .options(
                selectinload(Article.sections),
                selectinload(Article.images),
            )
        )
        result = await self.db.execute(q)
        return result.scalar_one_or_none()

    async def get_summary_for_topic(self, topic: str) -> list[Article]:
        q = (
            select(Article)
            .where(
                Article.topic == CoursewareTopic(topic),
                Article.is_published == True,
            )
            .order_by(Article.updated_at.desc())
        )
        result = await self.db.execute(q)
        return list(result.scalars().all())

    async def search_articles(self, query: str, limit: int = 20) -> list[Article]:
        search_term = f"%{query}%"
        q = (
            select(Article)
            .where(
                Article.is_published == True,
                or_(
                    Article.title.ilike(search_term),
                    Article.content.ilike(search_term),
                    Article.summary.ilike(search_term),
                ),
            )
            .order_by(Article.updated_at.desc())
            .limit(limit)
        )
        result = await self.db.execute(q)
        return list(result.scalars().all())
