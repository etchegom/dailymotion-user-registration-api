from __future__ import annotations

from fastapi import status


class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


class UserAlreadyExistsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="user_already_exists",
            message="Registration initiated, please check your email",
            status_code=status.HTTP_202_ACCEPTED,
        )


class MailerServiceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="mailer_service_error",
            message="Mailer service error",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


class InvalidCredentialsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="invalid_credentials",
            message="Invalid email or password",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class InvalidActivationCodeError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="invalid_activation_code",
            message="Invalid activation code",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


class ActivationCodeExpiredError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="activation_code_expired",
            message="Activation code has expired",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
