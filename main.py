from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import task_routers, user_routers, admin_routers

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def home():
    return {"message": "Server is running..."}


app.include_router(task_routers.router, prefix="/tasks", tags=["tasks"])
app.include_router(user_routers.router, prefix="/users", tags=["users"])
app.include_router(admin_routers.router, prefix="/admin", tags=["admin"])
