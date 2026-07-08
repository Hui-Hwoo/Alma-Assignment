from uuid import UUID

from pydantic import BaseModel


class ProfileResponse(BaseModel):
    id: UUID
    role: str

    model_config = {"from_attributes": True}
