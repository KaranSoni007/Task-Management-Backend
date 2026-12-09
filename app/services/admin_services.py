from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user_models import ApprovalStatus, Role, User


class AdminAlreadyReviewedError(Exception):
    """Raised when an admin request has already been approved or rejected."""

    def __init__(self, current_status: str) -> None:
        self.current_status = current_status
        super().__init__(f"Admin request already {current_status}")


async def get_pending_admin_requests(db: AsyncSession):
    result = await db.execute(
        select(User)
        .where(
            User.user_role == Role.ADMIN.value,
            User.approval_status == ApprovalStatus.PENDING.value,
        )
        .order_by(User.created_at.desc())
    )
    return result.scalars().all()


async def review_admin_request(
    db: AsyncSession, user_id: int, approval_status: str
):
    result = await db.execute(
        select(User).where(User.user_id == user_id, User.user_role == Role.ADMIN.value)
    )
    user = result.scalar_one_or_none()
    if user is None:
        return None

    # Prevent re-reviewing an already approved or rejected admin request.
    if user.approval_status != ApprovalStatus.PENDING.value:
        raise AdminAlreadyReviewedError(user.approval_status)

    user.approval_status = approval_status
    await db.commit()
    await db.refresh(user)
    return user
