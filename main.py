from fastapi import FastAPI
from app.routers import task_routers, user_routers


app = FastAPI()

@app.get("/")
async def home():
    return {"message": "Server is running..."}

app.include_router(task_routers.router, prefix="/tasks", tags=["tasks"])
app.include_router(user_routers.router, prefix="/users", tags=["users"])