from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.admin import AdminUser
from app.core.security import get_password_hash, verify_password

async def get_admin_by_email(db: AsyncSession, email: str) -> AdminUser | None:
    result = await db.execute(select(AdminUser).where(AdminUser.email == email))
    return result.scalar_one_or_none()
async def create_admin(db: AsyncSession, email: str, password: str) -> AdminUser:
    hashed = get_password_hash(password)
    admin = AdminUser(email=email, hashed_password=hashed)
    db.add(admin)
    await db.commit()
    await db.refresh(admin)
    return admin
async def authenticate_admin(db: AsyncSession, email: str, password: str) -> AdminUser | None:
    admin = await get_admin_by_email(db, email)
    if not admin or not verify_password(password, admin.hashed_password):
        return None
    return admin