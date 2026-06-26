from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.api.auth import router as auth_router
from app.api.questions import router as questions_router
from app.api.spaced_repetition import router as spaced_repetition_router
from app.api.weakness import router as weakness_router
from app.api.study_tools import router as study_router
from app.api.predictor import router as predictor_router
from app.api.ccs import router as ccs_router
from app.api.ai_tutor import router as ai_tutor_router
from app.api.dss import router as dss_router
from app.api.analytics import router as analytics_router
from app.api.courseware import router as courseware_router
from app.api.cms import router as cms_router
from app.api.subscription import router as subscription_router
from app.api.beta import router as beta_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(questions_router, prefix=settings.API_PREFIX)
app.include_router(spaced_repetition_router, prefix=settings.API_PREFIX)
app.include_router(weakness_router, prefix=settings.API_PREFIX)
app.include_router(study_router, prefix=settings.API_PREFIX)
app.include_router(predictor_router, prefix=settings.API_PREFIX)
app.include_router(ccs_router, prefix=settings.API_PREFIX)
app.include_router(ai_tutor_router, prefix=settings.API_PREFIX)
app.include_router(dss_router, prefix=settings.API_PREFIX)
app.include_router(analytics_router, prefix=settings.API_PREFIX)
app.include_router(courseware_router, prefix=settings.API_PREFIX)
app.include_router(cms_router, prefix=settings.API_PREFIX)
app.include_router(subscription_router, prefix=settings.API_PREFIX)
app.include_router(beta_router, prefix=settings.API_PREFIX)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}
