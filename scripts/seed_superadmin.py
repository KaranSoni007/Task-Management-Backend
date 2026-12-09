# Run from project root: uv run python -m scripts.seed_superadmin
import asyncio
import os
from dotenv import load_dotenv
from sqlalchemy import select
from app.core.security import hash_password
from app.db.database import AsyncSessionLocal, engine
from app.models.user_models import ApprovalStatus, Role, User

load_dotenv()


async def seed_superadmin() -> None:
    name = os.getenv("SUPERADMIN_NAME", "Super Admin").strip()
    raw_email = os.getenv("SUPERADMIN_EMAIL", "")
    email = raw_email.strip().lower()
    password = os.getenv("SUPERADMIN_PASSWORD", "")

    if not name or not email or not password:
        raise ValueError(
            "SUPERADMIN_NAME, SUPERADMIN_EMAIL, and SUPERADMIN_PASSWORD must be set in .env"
        )

    if len(password) < 8:
        raise ValueError("SUPERADMIN_PASSWORD must be at least 8 characters long")

    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(User).where(User.email == email))
            existing_user = result.scalar_one_or_none()

            if existing_user:
                # Never silently elevate an existing non-superadmin account.
                if existing_user.user_role != Role.SUPERADMIN.value:
                    raise RuntimeError(
                        f"Cannot seed superadmin: {email} already exists with role '{existing_user.user_role}'"
                    )
                print(f"Superadmin already exists: {email}")
                return

            superadmin = User(
                user_name=name,
                email=email,
                password_hash=hash_password(password),
                user_role=Role.SUPERADMIN.value,
                approval_status=ApprovalStatus.APPROVED.value,
                is_active=True,
            )
            db.add(superadmin)
            await db.commit()
            print(f"Superadmin created: {email}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_superadmin())