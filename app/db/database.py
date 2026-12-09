import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from environment variables")

engine = create_async_engine(url=DATABASE_URL)


AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,  # Keep attributes accessible after commit in async sessions.
)


async def get_db():
    async with AsyncSessionLocal() as db:
        try:
            yield db
        except Exception:
            await db.rollback()
            raise
