import threading
import time
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.tasks import router as tasks_router
from app.routers.admin_tasks import router as admin_tasks_router
from app.routers.inquiries import router as inquiries_router
from app.routers.inject_tasks import router as inject_tasks_router
from app.db.session import SessionLocal, engine
from app.db.models import Base

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastUMI API", version="1.0.0", root_path="")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(tasks_router, prefix="/api")
app.include_router(admin_tasks_router, prefix="/api")
app.include_router(inquiries_router, prefix="/api")
app.include_router(inject_tasks_router, prefix="/api")

SYNC_INTERVAL_SECONDS = 12 * 60 * 60  # 12 小时

def _run_tag_sync():
    from app.services.task_service import task_service
    db = SessionLocal()
    try:
        task_service.syncSystemTags(db)
        logging.info("[Cron] 系统标签同步完成")
    except Exception as e:
        logging.error(f"[Cron] 系统标签同步失败: {e}")
    finally:
        db.close()

def _tag_sync_loop():
    # 启动后 10 秒执行首次同步
    time.sleep(10)
    _run_tag_sync()
    while True:
        time.sleep(SYNC_INTERVAL_SECONDS)
        _run_tag_sync()

@app.on_event("startup")
def startup_event():
    thread = threading.Thread(target=_tag_sync_loop, daemon=True)
    thread.start()
    logging.info("[Cron] 系统标签定时同步已启动 (每12小时)")

@app.get("/")
def read_root():
    return {"message": "FastUMI API is running"}
