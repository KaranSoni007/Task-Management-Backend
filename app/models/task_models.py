from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from app.db.base import Base
from sqlalchemy.orm import relationship


class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, nullable=False)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=True,  # Kept nullable for legacy anonymous rows; API routes always scope to current_user.
        index=True,
    )
    title = Column(String(20), nullable=False)
    description = Column(String)
    is_completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    user = relationship("User", back_populates="tasks")
