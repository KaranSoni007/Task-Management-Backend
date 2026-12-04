from fastapi import FastAPI
from app.routers import tasks, users


app = FastAPI()

@app.get("/")
async def home():
    return {"message": "Server is running..."}

app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(users.router, prefix="/users", tags=["users"])