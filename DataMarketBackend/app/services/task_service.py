from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, or_
from app.db.models import DataMarketTask, Category, Tag
from app.schemas.task import TaskCreate, TaskUpdate
from datetime import datetime, timedelta
import json

CDN_BASE_URL = "https://data-market-qa.tos-cn-beijing.volces.com/"


def _full_image_url(path: str) -> str:
    if path and not path.startswith("http"):
        return CDN_BASE_URL + path
    return path


def _parse_desc(task: DataMarketTask) -> list:
    if task.desc and task.desc != '暂无详细描述':
        return task.desc.split('→')
    return []


def _parse_operate_steps(task: DataMarketTask) -> list:
    if task.operate_steps:
        try:
            return json.loads(task.operate_steps)
        except Exception:
            pass
    return []


class TaskService:
    def getDataMarketTasks(self, db: Session):
        tasks = db.query(DataMarketTask).filter(DataMarketTask.status == 1).all()
        return self.formatDataMarketTasks(tasks)

    def formatDataMarketTasks(self, tasks):
        result = []
        for task in tasks:
            l1l2_set = {
                f"{cat.parent.name}/{cat.name}"
                for cat in task.categories if cat.parent
            }
            result.append({
                "uid": task.uid,
                "id": task.sku,
                "name": task.name,
                "desc": _parse_desc(task),
                "duration": task.duration,
                "operation_type": task.operation_type,
                "demand_count": task.demand_count,
                "image": task.image,
                "tags": [t.name for t in task.tags],
                "l1l2Ids": list(l1l2_set),
                "status": task.status,
                "operate_steps": _parse_operate_steps(task),
                "source_object_key": task.source_object_key,
            })
        return result
    
    def getTaskViews(self, db: Session, id: str):
        task = db.query(DataMarketTask).filter(DataMarketTask.sku == id).first()
        return task.view_count if task else 0
    
    def incrementTaskViews(self, db: Session, id: str, count: int):
        task = db.query(DataMarketTask).filter(DataMarketTask.sku == id).first()
        if task:
            task.view_count += count
            db.commit()
            db.refresh(task)
        return task.view_count if task else 0
    
    def getLatestPublishedTasks(self, db: Session):
        tasks = db.query(DataMarketTask).filter(DataMarketTask.status == 1)\
            .order_by(DataMarketTask.published_at.desc()).limit(3).all()
        
        result = []
        for task in tasks:
            l1_name = next((c.name for c in task.categories if not c.parent_id), '')
            l2_name = next((c.name for c in task.categories if c.parent_id), '')
            
            category_path = f"{l1_name}/{l2_name}" if l2_name else l1_name
            
            result.append({
                "id": task.sku,
                "name": task.name,
                "categoryPath": category_path,
                "publishedAt": task.published_at
            })
        return result
    
    def getAdminTaskList(self, db: Session, current: int = 1, size: int = 10, filters: dict = {}):
        skip = (current - 1) * size
        query = db.query(DataMarketTask).options(joinedload(DataMarketTask.tags), joinedload(DataMarketTask.categories))

        if filters.get("status") is not None:
            query = query.filter(DataMarketTask.status == filters["status"])

        if filters.get("sku"):
            query = query.filter(DataMarketTask.sku.contains(filters["sku"]))

        if filters.get("name"):
            query = query.filter(DataMarketTask.name.contains(filters["name"]))

        # 处理分类过滤 - 使用子查询避免多次 JOIN
        # 如果同时选择了L1和L2，只根据L2筛选（因为L2是L1的子分类）
        if filters.get("l2_name"):
            category_query = db.query(DataMarketTask.id).join(DataMarketTask.categories)
            category_query = category_query.filter(Category.name == filters["l2_name"])
            query = query.filter(DataMarketTask.id.in_(category_query))
        elif filters.get("l1_name"):
            category_query = db.query(DataMarketTask.id).join(DataMarketTask.categories)
            category_query = category_query.filter(Category.name == filters["l1_name"])
            query = query.filter(DataMarketTask.id.in_(category_query))

        # 处理标签过滤 - 使用子查询避免多次 JOIN，每个分类内是 OR 关系，分类间是 AND 关系
        if filters.get("tags") and len(filters["tags"]) > 0:
            tag_query = db.query(DataMarketTask.id).join(DataMarketTask.tags)
            tag_query = tag_query.filter(Tag.name.in_(filters["tags"]))
            query = query.filter(DataMarketTask.id.in_(tag_query))
        
        # 采集单元标签（单臂、双臂等）- 同一分类内是 OR 关系
        if filters.get("acquisition_unit_tags") and len(filters["acquisition_unit_tags"]) > 0:
            acq_query = db.query(DataMarketTask.id).join(DataMarketTask.tags)
            acq_query = acq_query.filter(Tag.name.in_(filters["acquisition_unit_tags"]))
            query = query.filter(DataMarketTask.id.in_(acq_query))
        
        # 夹爪类型标签（平动夹爪、非平动夹爪等）- 同一分类内是 OR 关系
        if filters.get("gripper_type_tags") and len(filters["gripper_type_tags"]) > 0:
            grip_query = db.query(DataMarketTask.id).join(DataMarketTask.tags)
            grip_query = grip_query.filter(Tag.name.in_(filters["gripper_type_tags"]))
            query = query.filter(DataMarketTask.id.in_(grip_query))
        
        # 营销标签（热销推荐、最新上架等）- 同一分类内是 OR 关系
        if filters.get("marketing_tags") and len(filters["marketing_tags"]) > 0:
            mkt_query = db.query(DataMarketTask.id).join(DataMarketTask.tags)
            mkt_query = mkt_query.filter(Tag.name.in_(filters["marketing_tags"]))
            query = query.filter(DataMarketTask.id.in_(mkt_query))

        # 使用独立的计数查询，避免 SQLAlchemy 2.0 的 count() 问题
        # 注意：由于涉及 join 操作，使用 distinct 来避免重复计数
        total = query.order_by(None).distinct().count()
        tasks = query.order_by(DataMarketTask.created_at.desc()).offset(skip).limit(size).all()
        
        items = []
        for task in tasks:
            items.append({
                "id": task.id,
                "sku": task.sku,
                "name": task.name,
                "duration": task.duration,
                "demandCount": task.demand_count,
                "image": task.image,
                "desc": _parse_desc(task),
                "status": task.status,
                "createdAt": task.created_at,
                "l1": [c.name for c in task.categories if not c.parent_id],
                "l2": [c.name for c in task.categories if c.parent_id],
                "tags": [t.name for t in task.tags],
                "operate_steps": _parse_operate_steps(task),
                "source_object_key": task.source_object_key,
            })
        
        return {"total": total, "items": items}
    
    def toggleAdminTaskStatus(self, db: Session, id: int, status: int):
        task = db.query(DataMarketTask).filter(DataMarketTask.id == id).first()
        if task:
            task.status = status
            tag_17 = db.query(Tag).filter(Tag.id == 17).first()
            if status == 1:
                task.published_at = datetime.now()
                if tag_17 and tag_17 not in task.tags:
                    task.tags.append(tag_17)
            else:
                if tag_17 and tag_17 in task.tags:
                    task.tags.remove(tag_17)
            db.commit()
            db.refresh(task)
        return task
    
    def getAdminFilterOptions(self, db: Session):
        categories = db.query(Category).filter(Category.parent_id == None).all()
        
        l1l2 = []
        for cat in categories:
            children = db.query(Category).filter(Category.parent_id == cat.id).all()
            l1l2.append({
                "id": cat.id,
                "name": cat.name,
                "children": [{"id": c.id, "name": c.name} for c in children]
            })
        
        tags_list = db.query(Tag).all()
        
        tags = {
            "acquisition_unit": ["单臂", "双臂", "头箍相机", "背包"],
            "gripper_type": ["平动夹爪", "非平动夹爪"],
            "all": [{"id": t.id, "name": t.name} for t in tags_list]
        }
        
        return {"l1l2": l1l2, "tags": tags}
    
    def updateAdminTaskInfo(self, db: Session, id: int, data: TaskUpdate):
        task = db.query(DataMarketTask).filter(DataMarketTask.id == id).first()
        if not task:
            return None
        
        if data.name is not None:
            task.name = data.name
        if data.desc is not None:
            task.desc = data.desc
        if data.duration is not None:
            task.duration = data.duration
        if data.demand_count is not None:
            task.demand_count = data.demand_count
        if data.operation_type is not None:
            task.operation_type = data.operation_type
        if data.image is not None:
            task.image = data.image
        if data.status is not None:
            task.status = data.status
            if data.status == 1:
                task.published_at = datetime.now()
        if data.operate_steps is not None:
            task.operate_steps = json.dumps(data.operate_steps) if data.operate_steps else "[]"
        if data.source_object_key is not None:
            task.source_object_key = data.source_object_key
        
        if data.tag_ids is not None:
            # 保护系统标签 17(最新上架) 和 19(最多播放)，防止被前端手动覆盖
            SYSTEM_TAG_IDS = {17, 19}
            existing_system_tags = [t for t in task.tags if t.id in SYSTEM_TAG_IDS]

            task.tags.clear()
            for tag_id in data.tag_ids:
                tag = db.query(Tag).filter(Tag.id == tag_id).first()
                if tag:
                    task.tags.append(tag)

            for sys_tag in existing_system_tags:
                if sys_tag not in task.tags:
                    task.tags.append(sys_tag)
        
        if data.category_ids is not None and len(data.category_ids) > 0:
            task.categories = []
            added_category_ids = set()
            
            for cat_id in data.category_ids:
                cat = db.query(Category).filter(Category.id == cat_id).first()
                if cat and cat.id not in added_category_ids:
                    task.categories.append(cat)
                    added_category_ids.add(cat.id)
                    
                    # 如果是二级分类(L2)，自动添加其对应的一级分类(L1)
                    if cat.parent_id:
                        parent_cat = db.query(Category).filter(Category.id == cat.parent_id).first()
                        if parent_cat and parent_cat.id not in added_category_ids:
                            task.categories.append(parent_cat)
                            added_category_ids.add(parent_cat.id)
        
        db.commit()
        db.refresh(task)
        return task
    
    def createAdminTask(self, db: Session, payload: TaskCreate):
        existing_task = db.query(DataMarketTask).filter(DataMarketTask.sku == payload.sku).first()
        if existing_task:
            raise ValueError(f"商品编号(SKU) {payload.sku} 已存在，请勿重复创建")
        
        stringified_steps = json.dumps(payload.operate_steps) if payload.operate_steps else "[]"
        
        if payload.status == 1:
            if 17 not in payload.tag_ids:
                payload.tag_ids.append(17)
        
        new_task = DataMarketTask(
            sku=payload.sku,
            uid=payload.uid or f"{payload.sku}_{int(datetime.now().timestamp())}",
            name=payload.name,
            desc=payload.desc,
            operate_steps=stringified_steps,
            duration=payload.duration,
            operation_type=payload.operation_type,
            demand_count=payload.demand_count if payload.demand_count is not None else 0,
            image=payload.image or f"{payload.sku}.png",
            status=payload.status,
            view_count=0,
            published_at=datetime.now() if payload.status == 1 else None,
            source_object_key=payload.source_object_key
        )
        
        if payload.category_ids and len(payload.category_ids) > 0:
            added_category_ids = set()
            for cat_id in payload.category_ids:
                cat = db.query(Category).filter(Category.id == cat_id).first()
                if cat and cat.id not in added_category_ids:
                    new_task.categories.append(cat)
                    added_category_ids.add(cat.id)
                    
                    # 如果是二级分类(L2)，自动添加其对应的一级分类(L1)
                    if cat.parent_id:
                        parent_cat = db.query(Category).filter(Category.id == cat.parent_id).first()
                        if parent_cat and parent_cat.id not in added_category_ids:
                            new_task.categories.append(parent_cat)
                            added_category_ids.add(parent_cat.id)
        
        if payload.tag_ids and len(payload.tag_ids) > 0:
            for tag_id in payload.tag_ids:
                tag = db.query(Tag).filter(Tag.id == tag_id).first()
                if tag:
                    new_task.tags.append(tag)
        
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        
        return new_task
    
    def getBackupTaskList(self, db: Session, current: int = 1, size: int = 10):
        skip = (current - 1) * size
        query = db.query(DataMarketTask).filter(DataMarketTask.status != 1)

        # 使用独立的计数查询，避免 SQLAlchemy 2.0 的 count() 问题
        total = query.order_by(None).count()
        tasks = query.order_by(DataMarketTask.created_at.desc()).offset(skip).limit(size).all()
        
        items = []
        for task in tasks:
            industry = ""
            l1_cats = [c for c in task.categories if not c.parent_id]
            if l1_cats:
                industry = l1_cats[0].name
            
            task_tags = [t.name for t in task.tags]
            
            items.append({
                "id": task.id,
                "sku": task.sku,
                "name": task.name,
                "image": task.image,
                "industry": industry,
                "taskTags": task_tags,
                "passCount": task.demand_count,
                "duration": task.duration,
                "evaluation": "通过"
            })
        
        return {"total": total, "current": current, "size": size, "items": items}
    
    def shelfBackupTask(self, db: Session, task_id: int, category_ids: list, tag_ids: list, count: int):
        task = db.query(DataMarketTask).filter(DataMarketTask.id == task_id).first()
        if not task:
            return None

        task.status = 1
        task.demand_count = count
        task.published_at = datetime.now()

        if category_ids:
            task.categories = []
            for cat_id in category_ids:
                cat = db.query(Category).filter(Category.id == cat_id).first()
                if cat:
                    task.categories.append(cat)

        if tag_ids:
            task.tags = []
            for tag_id in tag_ids:
                tag = db.query(Tag).filter(Tag.id == tag_id).first()
                if tag:
                    task.tags.append(tag)

        # 上架时自动追加标签 17 (最新上架)
        tag_17 = db.query(Tag).filter(Tag.id == 17).first()
        if tag_17 and tag_17 not in task.tags:
            task.tags.append(tag_17)

        db.commit()
        db.refresh(task)
        return task
    
    def getFilterOptions(self, db: Session):
        return self.getAdminFilterOptions(db)

    def initMarketingTags(self, db: Session):
        """初始化 4 个营销标签：热销推荐、最新上架、为您推荐、最多播放"""
        marketing_tags = ['热销推荐', '最新上架', '为您推荐', '最多播放']
        created = []
        for tag_name in marketing_tags:
            existing = db.query(Tag).filter(Tag.name == tag_name).first()
            if not existing:
                new_tag = Tag(name=tag_name)
                db.add(new_tag)
                db.commit()
                db.refresh(new_tag)
                created.append({"id": new_tag.id, "name": new_tag.name})
        return created

    def syncSystemTags(self, db: Session):
        """同步系统标签：
        标签 17（最新上架）= 7天内上架的任务
        标签 19（最多播放）= 播放量 Top 10
        """
        tag_17 = db.query(Tag).filter(Tag.id == 17).first()
        tag_19 = db.query(Tag).filter(Tag.id == 19).first()

        if not tag_17 and not tag_19:
            return {"message": "标签 17/19 不存在，请先执行 marketing-tags-init"}

        result = {}

        if tag_17:
            # 7天内上架且 status=1 的任务
            seven_days_ago = datetime.now() - timedelta(days=7)
            recent_tasks = db.query(DataMarketTask).filter(
                DataMarketTask.status == 1,
                DataMarketTask.published_at >= seven_days_ago
            ).all()

            # 替换标签 17 的任务关联
            tag_17.tasks.clear()
            for task in recent_tasks:
                tag_17.tasks.append(task)
            result["tag_17_count"] = len(recent_tasks)

        if tag_19:
            # 播放量 Top 20（仅包含已上传视频的任务）
            top_tasks = db.query(DataMarketTask).filter(
                DataMarketTask.status == 1,
                DataMarketTask.source_object_key.isnot(None),
                DataMarketTask.source_object_key != ''
            ).order_by(DataMarketTask.view_count.desc()).limit(10).all()

            # 替换标签 19 的任务关联
            tag_19.tasks.clear()
            for task in top_tasks:
                tag_19.tasks.append(task)
            result["tag_19_count"] = len(top_tasks)

        db.commit()
        return result

task_service = TaskService()
