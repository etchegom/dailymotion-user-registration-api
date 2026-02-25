from __future__ import annotations

from fastapi import Depends
from fastapi import Request

from app.db.pool import Database
from app.services.email_gateway import EmailGateway
from app.services.registration_service import RegistrationService
from app.services.user_repository import UserRepository
from app.settings import settings


def get_database(request: Request) -> Database:
    return request.app.state.database


def get_user_repository(db: Database = Depends(get_database)) -> UserRepository:
    return UserRepository(db.pool)


def get_email_gateway() -> EmailGateway:
    return EmailGateway(
        url=settings.email_api_url,
        timeout_seconds=settings.email_api_timeout_seconds,
    )


def get_registration_service(
    user_repository: UserRepository = Depends(get_user_repository),
    email_gateway: EmailGateway = Depends(get_email_gateway),
) -> RegistrationService:
    return RegistrationService(
        user_repository=user_repository,
        email_gateway=email_gateway,
        code_ttl_seconds=settings.code_ttl_seconds,
    )
