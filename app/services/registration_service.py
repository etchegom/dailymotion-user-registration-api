from __future__ import annotations

from datetime import datetime
from datetime import timedelta
from datetime import timezone

from app.exceptions import ActivationCodeExpiredError
from app.exceptions import InvalidActivationCodeError
from app.exceptions import InvalidCredentialsError
from app.exceptions import UserAlreadyExistsError
from app.security import check_password
from app.security import generate_activation_code
from app.security import hash_password
from app.services.email_gateway import EmailGateway
from app.services.models import User
from app.services.user_repository import UserRepository


class RegistrationService:
    def __init__(
        self,
        user_repository: UserRepository,
        email_gateway: EmailGateway,
        code_ttl_seconds: int,
    ):
        self._user_repository = user_repository
        self._email_gateway = email_gateway
        self._code_ttl_seconds = code_ttl_seconds

    async def register_user(self, email: str, password: str) -> User:
        user = await self._user_repository.get_user_by_email(email)
        if user is not None:
            # TODO: implement logging (+ sentry ?)
            raise UserAlreadyExistsError()

        password_hash = hash_password(password)
        activation_code = generate_activation_code()

        async with self._user_repository.transaction() as conn:
            user = await self._user_repository.create_user(
                email=email,
                password_hash=password_hash,
                activation_code=activation_code,
                conn=conn,
            )
            await self._email_gateway.send_activation_code(email=email, code=activation_code)

        return user

    async def activate_user(self, email: str, password: str, code: str) -> None:
        user = await self._user_repository.get_user_by_email(email)
        if user is None or not check_password(password, user.password_hash):
            raise InvalidCredentialsError()

        if user.is_active:
            return

        if user.activation_code != code:
            raise InvalidActivationCodeError()

        age = datetime.now(timezone.utc) - user.code_created_at
        if age > timedelta(seconds=self._code_ttl_seconds):
            raise ActivationCodeExpiredError()

        await self._user_repository.activate_user(user.id)

    async def resend_activation(self, email: str, password: str) -> None:
        user = await self._user_repository.get_user_by_email(email)
        if user is None or not check_password(password, user.password_hash):
            raise InvalidCredentialsError()

        if user.is_active:
            return

        activation_code = generate_activation_code()

        async with self._user_repository.transaction() as conn:
            await self._user_repository.update_activation_code(
                user_id=user.id, activation_code=activation_code, conn=conn
            )
            await self._email_gateway.send_activation_code(email=user.email, code=activation_code)
