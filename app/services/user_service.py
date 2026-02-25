import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.user import acquire_lock as crud_acquire_lock
from app.crud.user import release_lock as crud_release_lock
from app.schemas.user import LockResponse

logger = logging.getLogger("botfarm.services")


class UserLockService:
    """Application-level locking logic for user accounts."""

    @staticmethod
    async def acquire(db: AsyncSession, user_id: str) -> LockResponse:
        try:
            uid = uuid.UUID(user_id)
        except ValueError:
            return LockResponse(
                user_id=uuid.UUID(int=0),
                locked=False,
                message="Invalid UUID format",
            )

        success, user = await crud_acquire_lock(db, uid)

        if user is None:
            logger.warning("Lock acquire failed – user not found: %s", user_id)
            return LockResponse(
                user_id=uid,
                locked=False,
                message="User not found",
            )

        if not success:
            logger.info("Lock acquire rejected – already locked: %s", user_id)
            return LockResponse(
                user_id=user.id,
                locked=True,
                locktime=user.locktime,
                message="User already locked",
            )

        logger.info("Lock acquired for user: %s at %s", user_id, user.locktime)
        return LockResponse(
            user_id=user.id,
            locked=True,
            locktime=user.locktime,
            message="Lock acquired",
        )

    @staticmethod
    async def release(db: AsyncSession, user_id: str) -> dict:
        try:
            uid = uuid.UUID(user_id)
        except ValueError:
            return {"success": False, "message": "Invalid UUID format"}

        success = await crud_release_lock(db, uid)
        if success:
            logger.info("Lock released for user: %s", user_id)
        else:
            logger.warning("Lock release failed – user not found: %s", user_id)
        return {
            "success": success,
            "message": "Lock released" if success else "User not found",
        }