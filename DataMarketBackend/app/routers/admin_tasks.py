from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.task_service import task_service
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusUpdate, BackupShelfRequest
from app.core.response import successResponse, errorResponse
from typing import Optional, List

router = APIRouter(prefix="/admin/tasks", tags=["admin_tasks"])

@router.get("")
def get_admin_task_list(
    current: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    status: Optional[int] = None,
    sku: Optional[str] = None,
    name: Optional[str] = None,
    l1_name: Optional[str] = None,
    l2_name: Optional[str] = None,
    tags: Optional[str] = None,
    acquisition_unit_tags: Optional[str] = None,
    gripper_type_tags: Optional[str] = None,
    marketing_tags: Optional[str] = None,
    db: Session = Depends(get_db)
):
    try:
        # 只有非空字符串才进行 split 操作，避免空字符串导致 [''] 的情况
        tags_list = tags.split(',') if tags and tags.strip() else []
        acquisition_unit_list = acquisition_unit_tags.split(',') if acquisition_unit_tags and acquisition_unit_tags.strip() else []
        gripper_type_list = gripper_type_tags.split(',') if gripper_type_tags and gripper_type_tags.strip() else []
        marketing_list = marketing_tags.split(',') if marketing_tags and marketing_tags.strip() else []
        
        filters = {
            "status": status,
            "sku": sku,
            "name": name,
            "l1_name": l1_name,
            "l2_name": l2_name,
            "tags": tags_list,
            "acquisition_unit_tags": acquisition_unit_list,
            "gripper_type_tags": gripper_type_list,
            "marketing_tags": marketing_list
        }
        
        result = task_service.getAdminTaskList(db, current, size, filters)

        return successResponse({
            "total": result["total"],
            "current": current,
            "size": size,
            "items": result["items"],
            # 同一筛选条件下 online / offline 两个 tab 的总数，省前端 2 个并发 count 请求
            "status_count": result.get("status_count", {"online": 0, "offline": 0}),
        })
    except Exception as e:
        return errorResponse(f"获取任务商品列表失败: {str(e)}")

@router.post("")
def create_admin_task(task: TaskCreate, db: Session = Depends(get_db)):
    try:
        if not task.sku or not task.name:
            return errorResponse("参数校验失败：商品编号(sku)和商品名称(name)为必填项", 400)
        
        new_task = task_service.createAdminTask(db, task)
        return successResponse(new_task)
    except ValueError as e:
        return errorResponse(str(e), 400)
    except Exception as e:
        return errorResponse(str(e))

@router.get("/skus")
def get_admin_task_skus(db: Session = Depends(get_db)):
    try:
        skus = task_service.getAdminTaskSkus(db)
        return successResponse(skus)
    except Exception as e:
        return errorResponse(f"获取商品 SKU 列表失败: {str(e)}")

@router.get("/filter")
def get_admin_filter_options(db: Session = Depends(get_db)):
    try:
        options = task_service.getAdminFilterOptions(db)
        return successResponse(options)
    except Exception as e:
        return errorResponse(f"获取筛选选项失败: {str(e)}")

@router.get("/backup")
def get_backup_task_list(
    current: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    db: Session = Depends(get_db)
):
    try:
        result = task_service.getBackupTaskList(db, current, size)
        return successResponse({
            "total": result["total"],
            "current": result["current"],
            "size": result["size"],
            "items": result["items"]
        })
    except Exception as e:
        return errorResponse(f"获取备用商品池失败: {str(e)}")

@router.post("/backup/shelf")
def shelf_backup_task(req: BackupShelfRequest, db: Session = Depends(get_db)):
    try:
        task = task_service.shelfBackupTask(db, req.taskId, req.categoryIds, req.tagIds, req.count)
        if not task:
            return errorResponse("任务不存在", 404)
        return successResponse(task, "上架成功")
    except Exception as e:
        return errorResponse(f"上架失败: {str(e)}")

@router.patch("/{id}")
def update_admin_task(id: int, task: TaskUpdate, db: Session = Depends(get_db)):
    try:
        updated_task = task_service.updateAdminTaskInfo(db, id, task)
        if not updated_task:
            return errorResponse("任务不存在", 404)
        return successResponse(updated_task)
    except Exception as e:
        return errorResponse(f"更新任务失败: {str(e)}")

@router.patch("/{id}/status")
def update_task_status(id: int, status_update: TaskStatusUpdate, db: Session = Depends(get_db)):
    try:
        updated_task = task_service.toggleAdminTaskStatus(db, id, status_update.status)
        if not updated_task:
            return errorResponse("任务不存在", 404)
        return successResponse(updated_task)
    except Exception as e:
        return errorResponse(f"更新任务状态失败: {str(e)}")


@router.patch("/{id}/tags")
def update_task_tags(id: int, task: TaskUpdate, db: Session = Depends(get_db)):
    try:
        updated_task = task_service.updateAdminTaskInfo(db, id, task)
        if not updated_task:
            return errorResponse("任务不存在", 404)
        return successResponse(updated_task)
    except Exception as e:
        return errorResponse(f"更新标签失败: {str(e)}")
