import asyncio
import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles

from app.core.database import Base, get_db
from app.main import app
from app.models.question import Question, QuestionOption, QuestionExplanation, QuestionDifficulty, QuestionSystem, QuestionDiscipline, QuestionExam
from app.models.courseware import Article, ArticleSection, ArticleImage, CoursewareTopic
from app.models.user import User, UserRole


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(element, compiler, **kw):
    return compiler.visit_JSON(element)


TEST_DATABASE_URL = "sqlite+aiosqlite://"

TEST_PASSWORD = "SecurePass123!"


@pytest_asyncio.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def engine():
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db(engine):
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def user_headers(client):
    tag = uuid.uuid4().hex[:8]
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": f"User_{tag}", "email": f"user_{tag}@test.com", "password": TEST_PASSWORD},
    )
    tokens = reg.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest_asyncio.fixture
async def admin_headers(client, db):
    tag = uuid.uuid4().hex[:8]
    reg = await client.post(
        "/api/v1/auth/register",
        json={"name": f"Admin_{tag}", "email": f"admin_{tag}@test.com", "password": TEST_PASSWORD},
    )
    tokens = reg.json()
    from sqlalchemy import select
    result = await db.execute(select(User).where(User.email == f"admin_{tag}@test.com"))
    user = result.scalar_one()
    user.role = UserRole.ADMIN
    await db.flush()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest_asyncio.fixture
async def sample_question(db):
    q = Question(
        id=uuid.uuid4(),
        stem="What is the first-line treatment for hypertension in an uncomplicated patient?",
        system=QuestionSystem.CARDIOLOGY,
        discipline=QuestionDiscipline.PHARMACOLOGY,
        exam=QuestionExam.STEP_1,
        difficulty=QuestionDifficulty.MEDIUM,
        correct_option_id=uuid.uuid4(),
    )
    db.add(q)
    opts = [
        QuestionOption(id=q.correct_option_id, question_id=q.id, label="A", text="ACE Inhibitor", order=0),
        QuestionOption(id=uuid.uuid4(), question_id=q.id, label="B", text="Beta Blocker", order=1),
        QuestionOption(id=uuid.uuid4(), question_id=q.id, label="C", text="CCB", order=2),
        QuestionOption(id=uuid.uuid4(), question_id=q.id, label="D", text="Diuretic", order=3),
    ]
    for o in opts:
        db.add(o)
    expl = QuestionExplanation(
        id=uuid.uuid4(), question_id=q.id,
        correct_rationale="ACE inhibitors are first-line.",
        distractors_rationale={"B": "Not first-line.", "C": "Not first-line.", "D": "Not first-line."},
        educational_objective="Know first-line hypertension treatment.",
        major_takeaway="ACE inhibitors are first-line.",
    )
    db.add(expl)
    await db.flush()
    await db.refresh(q, ["options", "explanation"])
    return q


@pytest_asyncio.fixture
async def sample_article(db):
    a = Article(
        id=uuid.uuid4(), title="Test Article", topic=CoursewareTopic.CARDIOLOGY,
        content="Full content.", summary="Summary.", is_published=True, version=1,
        author_id=uuid.uuid4(),
    )
    db.add(a)
    sec = ArticleSection(id=uuid.uuid4(), article_id=a.id, title="Section 1", content="Section content.", order=0)
    db.add(sec)
    await db.flush()
    return a
