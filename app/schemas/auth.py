from typing import Annotated

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: str | None = None


class AdminCreate(BaseModel):
    email: EmailStr
    password: Annotated[str, Field(min_length=8, max_length=72)]


class AdminResponse(BaseModel):
    email: EmailStr
    is_active: bool
    is_superuser: bool