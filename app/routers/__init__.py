from __future__ import annotations

from app.routers.health import router as health_router
from app.routers.registration import router as registration_router

__all__ = [
    "health_router",
    "registration_router",
]
