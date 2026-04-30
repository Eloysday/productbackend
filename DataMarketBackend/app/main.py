from fastapi import FastAPI
from app.routers.tasks import router as tasks_router
from app.routers.admin_tasks import router as admin_tasks_router
from app.routers.inquiries import router as inquiries_router
from app.routers.inject_tasks import router as inject_tasks_router
from app.db.session import engine
from app.db.models import Base

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastUMI API", version="1.0.0")

# 注册路由
app.include_router(tasks_router, prefix="/api")
app.include_router(admin_tasks_router, prefix="/api")
app.include_router(inquiries_router, prefix="/api")
app.include_router(inject_tasks_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "FastUMI API is running"}
