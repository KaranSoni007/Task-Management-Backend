from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.task_models import Task
from app.schemas.task_schemas import TaskCreate, TaskUpdate


async def get_tasks(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())
    )
    return result.scalars().all()


async def get_task(db: AsyncSession, task_id: int, user_id: int):
    result = await db.execute(
        select(Task).where(Task.task_id == task_id, Task.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def create_task(db: AsyncSession, user_id: int, task_data: TaskCreate):
    task = Task(**task_data.model_dump(), user_id=user_id)
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def update_task(
    db: AsyncSession, task_id: int, user_id: int, task_data: TaskUpdate
):
    task = await get_task(db, task_id, user_id)
    if task is None:
        return None

    task.title = task_data.title
    task.description = task_data.description
    task.is_completed = task_data.is_completed

    await db.commit()
    await db.refresh(task)
    return task


async def delete_task(db: AsyncSession, task_id: int, user_id: int):
    task = await get_task(db, task_id, user_id)
    if task is None:
        return False

    await db.delete(task)
    await db.commit()
    return True


async def delete_all_tasks(db: AsyncSession, user_id: int):
    await db.execute(delete(Task).where(Task.user_id == user_id))
    await db.commit()
