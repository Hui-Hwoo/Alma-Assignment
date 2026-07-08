from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class NotificationEmailResponse(BaseModel):
    id: UUID
    name: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationEmailListResponse(BaseModel):
    items: list[NotificationEmailResponse]


class CreateNotificationEmailRequest(BaseModel):
    name: str
    email: str


class UpdateNotificationEmailRequest(BaseModel):
    name: str | None = None
    email: str | None = None
