from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import status
from fastapi.security import HTTPBasic
from fastapi.security import HTTPBasicCredentials

from app.dependencies import get_registration_service
from app.schemas.registration import ActivateUserRequest
from app.schemas.registration import ActivateUserResponse
from app.schemas.registration import RegisterUserRequest
from app.schemas.registration import RegisterUserResponse
from app.services.registration_service import RegistrationService

router = APIRouter(prefix="/users", tags=["registration"])

security = HTTPBasic()


@router.post("/", response_model=RegisterUserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    body: RegisterUserRequest,
    service: RegistrationService = Depends(get_registration_service),
) -> dict:
    user = await service.register_user(body.email, body.password)
    return {"id": user.id, "email": user.email, "is_active": user.is_active}


@router.post("/activate", response_model=ActivateUserResponse, status_code=status.HTTP_200_OK)
async def activate_user(
    body: ActivateUserRequest,
    credentials: HTTPBasicCredentials = Depends(security),
    service: RegistrationService = Depends(get_registration_service),
) -> dict:
    await service.activate_user(
        email=credentials.username, password=credentials.password, code=body.code
    )
    return {"message": "User activated successfully."}


@router.post(
    "/resend-activation", response_model=ActivateUserResponse, status_code=status.HTTP_200_OK
)
async def resend_activation(
    credentials: HTTPBasicCredentials = Depends(security),
    service: RegistrationService = Depends(get_registration_service),
) -> dict:
    await service.resend_activation(email=credentials.username, password=credentials.password)
    return {"message": "Activation code updated and sent successfully."}
