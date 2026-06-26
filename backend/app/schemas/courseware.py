import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.courseware import CoursewareTopic


class ArticleSectionResponse(BaseModel):
    id: uuid.UUID
    title: str
    content: str
    order: int

    class Config:
        from_attributes = True


class ArticleImageResponse(BaseModel):
    id: uuid.UUID
    url: str
    caption: str | None = None
    alt_text: str | None = None
    order: int

    class Config:
        from_attributes = True


class ArticleSummary(BaseModel):
    id: uuid.UUID
    title: str
    topic: str
    discipline: str | None = None
    exam: str | None = None
    summary: str
    is_published: bool
    version: int
    author_id: uuid.UUID
    updated_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class ArticleResponse(ArticleSummary):
    content: str
    sections: list[ArticleSectionResponse] = []
    images: list[ArticleImageResponse] = []


class ArticleCreate(BaseModel):
    title: str
    topic: CoursewareTopic
    discipline: str | None = None
    exam: str | None = None
    content: str
    summary: str


class ArticleUpdate(BaseModel):
    title: str | None = None
    topic: CoursewareTopic | None = None
    discipline: str | None = None
    exam: str | None = None
    content: str | None = None
    summary: str | None = None
    sections: list[dict] | None = None
    images: list[dict] | None = None


class CoursewareTopicResponse(BaseModel):
    topic: str
    label: str
    article_count: int = 0
