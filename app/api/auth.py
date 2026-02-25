import logging
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.security import create_access_token
from app.crud.admin import authenticate_admin, create_admin, get_admin_by_email
from app.db.session import DBDep
from app.schemas.auth import AdminCreate, AdminResponse, Token

logger = logging.getLogger("botfarm.auth")
router = APIRouter()

_settings = get_settings()


@router.post("/login", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DBDep,
) -> Token:
    admin = await authenticate_admin(db, form_data.username, form_data.password)
    if not admin:
        logger.warning("Failed login attempt for: %s", form_data.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        subject=admin.email,
        expires_delta=timedelta(minutes=_settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    logger.info("Admin logged in: %s", admin.email)
    return Token(access_token=access_token)


@router.post(
    "/register",
    response_model=AdminResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_admin(admin_in: AdminCreate, db: DBDep) -> AdminResponse:
    logger.info("Registration attempt for email=%s", admin_in.email)
    existing = await get_admin_by_email(db, admin_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    admin = await create_admin(db, admin_in.email, admin_in.password)
    logger.info("Admin created: %s", admin.email)
    return AdminResponse(
        email=admin.email,
        is_active=admin.is_active,
        is_superuser=admin.is_superuser,
    )