from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool

from app.config import load_settings
from app.shared.database import Database

settings = load_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Libera el motor al apagar. No lo crea: arrancar no necesita la base."""
    try:
        yield
    finally:
        await run_in_threadpool(app.state.database.dispose)


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)
app.state.settings = settings
app.state.database = Database(settings.database_url)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "application": settings.app_name,
    }
