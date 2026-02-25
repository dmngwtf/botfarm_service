import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentAdmin
from app.crud.user import create_user, get_all_users
from app.db.session import DBDep
from app.schemas.user import LockResponse, PaginatedUsersResponse, UserCreate, UserResponse
from app.services.user_service import UserLockService

logger = logging.getLogger("botfarm.users")
router = APIRouter()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_new_user(
    user_in: UserCreate,
    db: DBDep,
    _: CurrentAdmin,
) -> UserResponse:
    user = await create_user(db, user_in)
    logger.info("User created: %s", user.login)
    return UserResponse.model_validate(user)


@router.get("/", response_model=PaginatedUsersResponse)
async def list_users(
    db: DBDep,
    _: CurrentAdmin,
    skip: Annotated[int, Query(ge=0, description="Records to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=200, description="Page size")] = 50,
) -> PaginatedUsersResponse:
    users = await get_all_users(db, skip=skip, limit=limit)
    total = await get_all_users(db, count_only=True)
    return PaginatedUsersResponse(
        total=int(total),  # type: ignore[arg-type]
        skip=skip,
        limit=limit,
        items=[UserResponse.model_validate(u) for u in users],  # type: ignore[union-attr]
    )


@router.post(
    "/{user_id}/acquire-lock",
    response_model=LockResponse,
    summary="Acquire an exclusive lock on a user account",
)
async def acquire_user_lock(
    user_id: uuid.UUID,
    db: DBDep,
    _: CurrentAdmin,
) -> LockResponse:
    result = await UserLockService.acquire(db, str(user_id))
    if not result.locked and "not found" in result.message.lower():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result.message)
    if result.locked and "already locked" in result.message:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=result.message)
    return result


@router.post(
    "/{user_id}/release-lock",
    summary="Release an existing lock from a user account",
)
async def release_user_lock(
    user_id: uuid.UUID,
    db: DBDep,
    _: CurrentAdmin,
) -> dict:
    result = await UserLockService.release(db, str(user_id))
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
    return result