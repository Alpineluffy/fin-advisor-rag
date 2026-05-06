from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine, Base
from app.config import get_settings
from app.routers import documents, query

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Enable pgvector and create all tables on startup
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Financial Advisor Assistant",
    description="""
    A GenAI tool that helps financial advisors answer client questions,
    summarize portfolios, and draft reports using secure RAG
    (Retrieval-Augmented Generation) from financial documents.
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow localhost in dev, real frontend URL in production
allowed_origins = ["http://localhost:3000"]
if settings.frontend_url:
    allowed_origins.append(settings.frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(query.router)


@app.get("/")
def root():
    return {
        "message": "AI Financial Advisor Assistant API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
