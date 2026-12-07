from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.config import settings
from backend.core.database import engine, getDatabase


@asynccontextmanager
async def session(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=session)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.getCorsOrigins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health(database: Annotated[AsyncSession, Depends(getDatabase)]):
    await database.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}


@app.get("/api/info")
def info():
    return {
        "name": "CSEWiki",
    }
