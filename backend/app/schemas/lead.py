from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class LeadCreateResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    first_name: str
    last_name: str
    email: str
    status: str
    created_at: datetime


class LeadListItem(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    first_name: str
    last_name: str
    email: str
    resume_original_filename: str | None = None
    status: str
    created_at: datetime


class LeadListResponse(BaseModel):
    items: list[LeadListItem]


class LeadDetailResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    first_name: str
    last_name: str
    email: str
    resume_original_filename: str | None = None
    resume_content_type: str | None = None
    resume_size_bytes: int | None = None
    status: str
    reached_out_at: datetime | None = None
    reached_out_by: UUID | None = None
    created_at: datetime
    updated_at: datetime


class ResumeUrlResponse(BaseModel):
    url: str
    expires_in: int


class StatusUpdateRequest(BaseModel):
    status: str = Field(pattern=r"^REACHED_OUT$")


class StatusUpdateResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    status: str
    reached_out_at: datetime
    reached_out_by: UUID
