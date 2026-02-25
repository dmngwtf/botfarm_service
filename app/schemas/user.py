import uuid
from datetime import datetime
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# ── Input schemas ─────────────────────────────────────────────────────────────

UUIDField = Annotated[
    str,
    Field(
        pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
    ),
]


class UserCreate(BaseModel):
    login: EmailStr
    password: str = Field(..., min_length=6, description="Plain-text password (stored hashed)")
    project_id: UUIDField  # type: ignore[valid-type]
    env: Literal["prod", "preprod", "stage"]
    domain: Literal["canary", "regular"] = "regular"


# ── Output schemas ────────────────────────────────────────────────────────────


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    login: EmailStr
    project_id: str
    env: str
    domain: str
    created_at: datetime
    updated_at: datetime
    locktime: Optional[datetime] = None


class LockResponse(BaseModel):
    user_id: uuid.UUID
    locked: bool
    locktime: Optional[datetime] = None
    message: str


# ── Pagination ────────────────────────────────────────────────────────────────


class PaginatedUsersResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[UserResponse]