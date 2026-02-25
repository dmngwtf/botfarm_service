import uuid
from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate


async def create_user(db: AsyncSession, user_in: UserCreate) -> User:
    db_user = User(
        login=user_in.login,
        password=user_in.password,  # caller decides hashing policy
        project_id=user_in.project_id,
        env=user_in.env,
        domain=user_in.domain,
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def get_all_users(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 50,
    *,
    count_only: bool = False,
) -> Sequence[User] | int:
    if count_only:
        result = await db.execute(select(func.count()).select_from(User))
        return result.scalar_one()
    result = await db.execute(
        select(User).order_by(User.created_at).offset(skip).limit(limit)
    )
    return result.scalars().all()


async def get_user_by_id(db: AsyncSession, user_id: uuid.UUID) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def acquire_lock(db: AsyncSession, user_id: uuid.UUID) -> tuple[bool, User | None]:
    """Attempt to acquire a lock on *user_id*.

    Returns ``(True, user)`` on success, ``(False, user)`` if already locked,
    ``(False, None)`` if user does not exist.
    """
    user = await get_user_by_id(db, user_id)
    if user is None:
        return False, None
    if user.locktime is not None:
        return False, user  # already locked
    user.locktime = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(user)
    return True, user


async def release_lock(db: AsyncSession, user_id: uuid.UUID) -> bool:
    """Release the lock on *user_id*. Returns ``False`` if user not found."""
    user = await get_user_by_id(db, user_id)
    if user is None:
        return False
    if user.locktime is None:
        return True  # idempotent – already unlocked
    user.locktime = None
    await db.commit()
    return True