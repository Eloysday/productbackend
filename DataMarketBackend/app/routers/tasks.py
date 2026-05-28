from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.task_service import task_service
from app.core.response import successResponse, errorResponse
from typing import Optional, List

router = APIRouter(prefix="/tasks", tags=["tasks"], redirect_slashes=False)

@router.get("")
def get_tasks(db: Session = Depends(get_db)):
    try:
        # demand_count >= 100 已在 service 层 SQL where 完成
        tasks = task_service.getDataMarketTasks(db)
        return successResponse(tasks)
    except Exception as e:
        return errorResponse(f"获取数据商城商品列表失败: {str(e)}")

@router.get("/filter")
def get_filter_options(db: Session = Depends(get_db)):
    try:
        options = task_service.getFilterOptions(db)
        return successResponse(options)
    except Exception as e:
        return errorResponse(f"获取筛选选项失败: {str(e)}")

@router.get("/latest-publish")
def get_latest_publish(db: Session = Depends(get_db)):
    try:
        tasks = task_service.getLatestPublishedTasks(db)
        return successResponse(tasks)
    except Exception as e:
        return errorResponse(f"获取最新上架任务失败: {str(e)}")

@router.get("/{sku}/views")
def get_task_views(sku: str, db: Session = Depends(get_db)):
    try:
        views = task_service.getTaskViews(db, sku)
        return successResponse(views)
    except Exception as e:
        return errorResponse(f"获取浏览量失败: {str(e)}")

@router.post("/{sku}/views")
def increment_task_views(sku: str, db: Session = Depends(get_db)):
    try:
        new_total = task_service.incrementTaskViews(db, sku, 1)
        return successResponse(new_total)
    except Exception as e:
        return errorResponse(f"更新浏览量失败: {str(e)}")
