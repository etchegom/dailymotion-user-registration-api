from __future__ import annotations

from fastapi import Depends
from fastapi import Request

from app.db.pool import Database
from app.services.registration_service import RegistrationService
from app.services.user_repository import UserRepository


def get_database(request: Request) -> Database:
    return request.app.state.database


def get_user_repository(db: Database = Depends(get_database)) -> UserRepository:
    return UserRepository(db.pool)


def get_registration_service(
    user_repository: UserRepository = Depends(get_user_repository),
) -> RegistrationService:
    return RegistrationService(
        user_repository=user_repository,
    )
