from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.migrations import run_migrations
from app.db.pool import Database
from app.routers import health_router
from app.routers import registration_router
from app.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    database = Database(settings.database_url)
    await database.connect()
    await run_migrations(database)
    app.state.database = database
    try:
        yield
    finally:
        await database.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    for router in [health_router, registration_router]:
        app.include_router(router, prefix="/api")

    return app


app = create_app()
