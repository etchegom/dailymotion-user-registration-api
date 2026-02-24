from __future__ import annotations

from app.exceptions import UserAlreadyExistsError
from app.security import generate_activation_code
from app.security import hash_password
from app.services.models import User
from app.services.user_repository import UserRepository


class RegistrationService:
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    async def register_user(self, email: str, password: str) -> User:
        user = await self._user_repository.get_user_by_email(email)
        if user is not None:
            # TODO: implement logging (+ sentry ?)
            raise UserAlreadyExistsError()

        password_hash = hash_password(password)

        user = await self._user_repository.create_user(
            email=email,
            password_hash=password_hash,
            activation_code=generate_activation_code(),
        )

        # TODO: Send activation email with the activation code here

        return user
