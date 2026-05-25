from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import DataMarketTask, Category, Tag
from app.data.all_tasks_data import allTasks
from app.services.task_service import task_service
from datetime import datetime
import json

router = APIRouter(prefix="/admin/script", tags=["inject_tasks"])

@router.get("/tasks-inject")
def inject_tasks(db: Session = Depends(get_db)):
    create_count = 0
    update_count = 0
    
    for task in allTasks:
        exists = db.query(DataMarketTask).filter(DataMarketTask.sku == task["id"]).first()
        
        category_ids = set()
        if task.get("l1l2Ids"):
            for l1l2 in task["l1l2Ids"]:
                parts = l1l2.split('/')
                l1_name = parts[0].strip() if len(parts) > 0 else ""
                l2_name = parts[1].strip() if len(parts) > 1 else ""
                
                if l1_name:
                    l1_cat = db.query(Category).filter(Category.name == l1_name, Category.parent_id == None).first()
                    if not l1_cat:
                        l1_cat = Category(name=l1_name)
                        db.add(l1_cat)
                        db.commit()
                        db.refresh(l1_cat)
                    category_ids.add(l1_cat.id)
                    
                    if l2_name:
                        l2_cat = db.query(Category).filter(Category.name == l2_name, Category.parent_id == l1_cat.id).first()
                        if not l2_cat:
                            l2_cat = Category(name=l2_name, parent_id=l1_cat.id)
                            db.add(l2_cat)
                            db.commit()
                            db.refresh(l2_cat)
                        category_ids.add(l2_cat.id)
        
        tag_ids = set()
        if task.get("tags"):
            for tag_name in task["tags"]:
                tag = db.query(Tag).filter(Tag.name == tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name)
                    db.add(tag)
                    db.commit()
                    db.refresh(tag)
                tag_ids.add(tag.id)
        
        current_status = task.get("status", 1)
        current_operate_steps = json.dumps(task.get("operate_steps", []))
        
        if exists:
            exists.uid = task["uid"]
            exists.name = task["name"]
            exists.desc = task.get("desc", "暂无详细描述")
            exists.operate_steps = current_operate_steps
            exists.duration = task["duration"]
            exists.operation_type = task["operation_type"]
            exists.demand_count = int(task["demand_count"])
            exists.image = task["image"]
            exists.status = current_status
            
            exists.categories.clear()
            for cat_id in category_ids:
                cat = db.query(Category).filter(Category.id == cat_id).first()
                if cat:
                    exists.categories.append(cat)
            
            exists.tags.clear()
            for tag_id in tag_ids:
                tag = db.query(Tag).filter(Tag.id == tag_id).first()
                if tag:
                    exists.tags.append(tag)
            
            db.commit()
            update_count += 1
        else:
            new_task = DataMarketTask(
                uid=task["uid"],
                sku=task["id"],
                name=task["name"],
                desc=task.get("desc", "暂无详细描述"),
                operate_steps=current_operate_steps,
                duration=task["duration"],
                operation_type=task["operation_type"],
                demand_count=int(task["demand_count"]),
                image=task["image"],
                status=current_status,
                view_count=0
            )
            
            for cat_id in category_ids:
                cat = db.query(Category).filter(Category.id == cat_id).first()
                if cat:
                    new_task.categories.append(cat)
            
            for tag_id in tag_ids:
                tag = db.query(Tag).filter(Tag.id == tag_id).first()
                if tag:
                    new_task.tags.append(tag)
            
            db.add(new_task)
            db.commit()
            create_count += 1
    
    return {
        "success": True,
        "message": f"注入成功！数据库共新增 {create_count} 条，更新 {update_count} 条数据。"
    }

@router.get("/marketing-tags-init")
def marketing_tags_init(db: Session = Depends(get_db)):
    """初始化营销标签：热销推荐、最新上架、为您推荐、最多播放"""
    try:
        result = task_service.initMarketingTags(db)
        return {
            "success": True,
            "message": (
                f"营销标签初始化完成：新增 {len(result['created'])} 个，"
                f"修正 {len(result['updated'])} 个，"
                f"已存在跳过 {len(result['skipped'])} 个"
            ),
            **result
        }
    except Exception as e:
        return {"success": False, "message": f"初始化失败: {str(e)}"}

@router.get("/system-tags-sync")
def system_tags_sync(db: Session = Depends(get_db)):
    """手动触发系统标签同步：标签17(最新上架)=7天内上架, 标签19(最多播放)=Top20"""
    try:
        result = task_service.syncSystemTags(db)
        return {
            "success": True,
            "message": "系统标签同步完成",
            "result": result
        }
    except Exception as e:
        return {"success": False, "message": f"同步失败: {str(e)}"}
