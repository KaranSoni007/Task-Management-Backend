from fastapi import FastAPI
from app.db.database import test_db
from app.routers import tasks, users


app = FastAPI()

@app.get("/")
async def test_home():
    result = await test_db()
    return {"database_status": result}

app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(users.router, prefix="/users", tags=["users"])