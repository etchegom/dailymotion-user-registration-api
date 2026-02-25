from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import JSONResponse

from app.db.migrations import run_migrations
from app.db.pool import Database
from app.exceptions import AppError
from app.routers import health_router
from app.routers import registration_router
from app.settings import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = Database(settings.database_url)
    await db.connect()
    await run_migrations(db)
    app.state.database = db
    try:
        yield
    finally:
        await db.close()


def add_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        content = {"detail": exc.message}
        if hasattr(exc, "code") and exc.code is not None:
            content["code"] = exc.code
            if exc.status_code >= 500:
                logger.error(f"Server error: {exc.message}", exc_info=exc)
            if exc.status_code == 422:
                logger.warning(f"Validation error: {exc.message}", exc_info=exc)
        return JSONResponse(status_code=exc.status_code, content=content)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    for router in [health_router, registration_router]:
        app.include_router(router, prefix="/api")

    add_exception_handlers(app)

    return app


app = create_app()
