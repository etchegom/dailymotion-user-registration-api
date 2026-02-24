from __future__ import annotations

import httpx

from app.exceptions import MailerServiceError


class EmailGateway:
    def __init__(self, url: str, timeout_seconds: int):
        self._url = url
        self._timeout_seconds = timeout_seconds

    async def send_activation_code(self, email: str, code: str) -> None:
        payload = {
            "to": email,
            "subject": "Activation code",
            "body": f"Your activation code is {code}",
        }
        async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
            response = await client.post(self._url, json=payload)

            try:
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise MailerServiceError() from exc
