from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import require_superadmin
from app.db.database import get_db
from app.models.user_models import User
from app.schemas.admin_schemas import AdminApprovalRequest
from app.schemas.user_schemas import UserResponse
from app.services import admin_services

router = APIRouter()


@router.get("/requests", response_model=list[UserResponse])
async def read_pending_admin_requests(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_superadmin),
):
    return await admin_services.get_pending_admin_requests(db)


@router.put("/requests/{user_id}", response_model=UserResponse)
async def review_admin_request(
    user_id: int,
    approval_data: AdminApprovalRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_superadmin),
):
    try:
        user = await admin_services.review_admin_request(
            db, user_id, approval_data.approval_status
        )
    except admin_services.AdminAlreadyReviewedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Admin not found"
        )
    return user

