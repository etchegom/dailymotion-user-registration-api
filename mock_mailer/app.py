from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel
from pydantic import EmailStr


class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str


app = FastAPI(title="Mock Mailer")


@app.post("/send")
async def send_email(payload: EmailRequest) -> dict[str, str]:
    print(f"[mock-mailer] to={payload.to} subject={payload.subject} body={payload.body}")
    return {"status": "sent"}
