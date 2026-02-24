from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app.dependencies import get_registration_service
from app.schemas.registration import RegisterUserRequest
from app.schemas.registration import RegisterUserResponse
from app.services.registration_service import RegistrationService

router = APIRouter(prefix="/users", tags=["registration"])


# TODO: implement rate limiting to prevent abuse of the registration endpoint


@router.post("/", response_model=RegisterUserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    body: RegisterUserRequest,
    service: RegistrationService = Depends(get_registration_service),
) -> RegisterUserResponse:
    user = await service.register_user(body.email, body.password)
    return RegisterUserResponse(id=user.id, email=user.email, is_active=user.is_active)
