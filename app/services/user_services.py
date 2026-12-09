from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import hash_password, verify_password
from app.models.user_models import User, Role, ApprovalStatus
from app.schemas.user_schemas import UserCreate

async def get_user_by_email(db: AsyncSession, email: str):
    # Normalize email for case-insensitive lookups.
    normalized_email = email.strip().lower()
    result = await db.execute(select(User).where(User.email == normalized_email))
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    user_data: UserCreate,
    user_role: str = Role.USER.value,
    approval_status: str = ApprovalStatus.APPROVED.value,
):
    normalized_email = user_data.email.strip().lower()
    existing_user = await get_user_by_email(db, normalized_email)
    if existing_user:
        return None

    user = User(
        user_name=user_data.user_name,
        user_role=user_role,
        approval_status=approval_status,
        email=normalized_email,
        password_hash=hash_password(user_data.password),
    )

    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        # Handle race condition when concurrent requests register the same email.
        await db.rollback()
        return None
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, email: str, password: str):
    user = await get_user_by_email(db, email)
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user