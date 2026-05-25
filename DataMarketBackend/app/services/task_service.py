from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, or_
from app.core.config import settings
from app.db.models import DataMarketTask, Category, Tag
from app.schemas.task import TaskCreate, TaskUpdate
from datetime import datetime, timedelta
import json


def _full_image_url(path: str) -> str:
    if path and not path.startswith("http"):
        return settings.CDN_BASE_URL + path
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
        # joinedload 一次性带出 categories / tags，避免每个 task 触发 N 次 lazy load；
        # demand_count >= 100 下沉到 SQL，减少传输和 router 层 list 推导
        tasks = (
            db.query(DataMarketTask)
            .options(
                joinedload(DataMarketTask.categories).joinedload(Category.parent),
                joinedload(DataMarketTask.tags),
            )
            .filter(DataMarketTask.status == 1, DataMarketTask.demand_count >= 100)
            .all()
        )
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
    
    def _applyAdminNonStatusFilters(self, db: Session, query, filters: dict):
        """把除 status 以外的筛选条件应用到 query 上。提取出来是为了让 status_count
        和列表共用同一份非 status 筛选基础。"""
        if filters.get("sku"):
            query = query.filter(DataMarketTask.sku.contains(filters["sku"]))
        if filters.get("name"):
            query = query.filter(DataMarketTask.name.contains(filters["name"]))

        # 分类过滤：有 L2 时按 L2 筛（支持逗号分隔多选），否则按 L1 筛
        if filters.get("l2_name"):
            l2_names = [n.strip() for n in filters["l2_name"].split(",") if n.strip()]
            sub = db.query(DataMarketTask.id).join(DataMarketTask.categories).filter(
                Category.name.in_(l2_names)
            )
            query = query.filter(DataMarketTask.id.in_(sub))
        elif filters.get("l1_name"):
            sub = db.query(DataMarketTask.id).join(DataMarketTask.categories).filter(
                Category.name == filters["l1_name"]
            )
            query = query.filter(DataMarketTask.id.in_(sub))

        # 四类标签：同组内 OR、组间 AND
        for key in ("tags", "acquisition_unit_tags", "gripper_type_tags", "marketing_tags"):
            names = filters.get(key)
            if names:
                sub = db.query(DataMarketTask.id).join(DataMarketTask.tags).filter(
                    Tag.name.in_(names)
                )
                query = query.filter(DataMarketTask.id.in_(sub))
        return query

    def getAdminTaskList(self, db: Session, current: int = 1, size: int = 10, filters: dict = {}):
        skip = (current - 1) * size

        # 1) 列表 query：在非 status 筛选基础上加 status（如有）
        base_query = db.query(DataMarketTask).options(
            joinedload(DataMarketTask.tags),
            joinedload(DataMarketTask.categories),
        )
        base_query = self._applyAdminNonStatusFilters(db, base_query, filters)

        query = base_query
        if filters.get("status") is not None:
            query = query.filter(DataMarketTask.status == filters["status"])

        total = query.order_by(None).distinct().count()
        tasks = query.order_by(DataMarketTask.created_at.desc()).offset(skip).limit(size).all()

        # 2) status_count：基于非 status 筛选 GROUP BY status 计数
        #    一次拿到 online / offline 两 tab 的总数，省掉前端 2 个并发 count 请求
        status_id_subq = self._applyAdminNonStatusFilters(
            db, db.query(DataMarketTask.id, DataMarketTask.status), filters
        ).distinct().subquery()
        status_rows = (
            db.query(status_id_subq.c.status, func.count(status_id_subq.c.id))
            .group_by(status_id_subq.c.status)
            .all()
        )
        status_counts_map = {s: c for s, c in status_rows}
        status_count = {
            "online": int(status_counts_map.get(1, 0)),
            "offline": int(status_counts_map.get(0, 0)),
        }
        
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

        return {"total": total, "items": items, "status_count": status_count}
    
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

        # 营销标签：按固定顺序返回 DB 中实际存在的营销 tag 名，前端无需硬编码
        _MARKETING_ORDER = ['热销推荐', '最新上架', '为您推荐', '最多播放']
        existing = {t.name for t in tags_list}
        marketing_tags = [name for name in _MARKETING_ORDER if name in existing]

        return {"l1l2": l1l2, "tags": tags, "marketing_tags": marketing_tags}
    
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
            # 保护系统标签 20(最新上架) 和 22(最多播放)，防止被前端手动覆盖
            SYSTEM_TAG_IDS = {20, 22}
            existing_system_tags = [t for t in task.tags if t.id in SYSTEM_TAG_IDS]

            # 一次性按 IN 取出所有需要的 Tag，替代 N 次 SELECT
            new_tags = (
                db.query(Tag).filter(Tag.id.in_(data.tag_ids)).all()
                if data.tag_ids else []
            )
            task.tags = list(new_tags)

            for sys_tag in existing_system_tags:
                if sys_tag not in task.tags:
                    task.tags.append(sys_tag)

        if data.category_ids is not None and len(data.category_ids) > 0:
            # 一次性取出所有指定 category，并补全 L2 对应的 L1（同样合并为 IN 查询）
            cats = db.query(Category).filter(Category.id.in_(data.category_ids)).all()
            parent_ids = {c.parent_id for c in cats if c.parent_id}
            if parent_ids:
                parent_ids -= {c.id for c in cats}
                if parent_ids:
                    cats += db.query(Category).filter(Category.id.in_(parent_ids)).all()

            seen = set()
            unique_cats = []
            for c in cats:
                if c.id not in seen:
                    unique_cats.append(c)
                    seen.add(c.id)
            task.categories = unique_cats
        
        db.commit()
        db.refresh(task)
        return task
    
    def createAdminTask(self, db: Session, payload: TaskCreate):
        existing_task = db.query(DataMarketTask).filter(DataMarketTask.sku == payload.sku).first()
        if existing_task:
            raise ValueError(f"商品编号(SKU) {payload.sku} 已存在，请勿重复创建")
        
        stringified_steps = json.dumps(payload.operate_steps) if payload.operate_steps else "[]"
        
        if payload.status == 1:
            if 20 not in payload.tag_ids:  # 20 = 最新上架
                payload.tag_ids.append(20)
        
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
            # 同 updateAdminTaskInfo 的策略：一次 IN 取所有 category，再补全 L2 对应的 L1
            cats = db.query(Category).filter(Category.id.in_(payload.category_ids)).all()
            parent_ids = {c.parent_id for c in cats if c.parent_id}
            if parent_ids:
                parent_ids -= {c.id for c in cats}
                if parent_ids:
                    cats += db.query(Category).filter(Category.id.in_(parent_ids)).all()

            seen = set()
            for c in cats:
                if c.id not in seen:
                    new_task.categories.append(c)
                    seen.add(c.id)

        if payload.tag_ids and len(payload.tag_ids) > 0:
            new_task.tags.extend(
                db.query(Tag).filter(Tag.id.in_(payload.tag_ids)).all()
            )
        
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
        """初始化 4 个营销标签，强制使用与前端 TAG_NAME_TO_ID 一致的固定 ID。
        - 已存在且 ID 正确：跳过
        - 已存在但 ID 不符：更新 name（将旧占位记录改名）
        - 不存在：用 INSERT OR REPLACE 写入指定 ID
        """
        MARKETING_TAGS = [
            (19, '热销推荐'),
            (20, '最新上架'),
            (21, '为您推荐'),
            (22, '最多播放'),
        ]
        created = []
        updated = []
        skipped = []

        for tag_id, tag_name in MARKETING_TAGS:
            by_id = db.query(Tag).filter(Tag.id == tag_id).first()
            by_name = db.query(Tag).filter(Tag.name == tag_name).first()

            if by_id and by_id.name == tag_name:
                skipped.append({"id": tag_id, "name": tag_name})
                continue

            if by_id:
                # ID 已被其他名字占用，直接覆盖 name
                by_id.name = tag_name
                db.commit()
                updated.append({"id": tag_id, "name": tag_name, "reason": "renamed"})
                continue

            if by_name:
                # 名字存在但 ID 不对，无法安全原地修改 PK；用原生 SQL 插入指定 ID 后删旧行
                db.execute(
                    __import__('sqlalchemy').text(
                        "INSERT OR REPLACE INTO tags (id, name) VALUES (:id, :name)"
                    ),
                    {"id": tag_id, "name": tag_name}
                )
                if by_name.id != tag_id:
                    db.delete(by_name)
                db.commit()
                updated.append({"id": tag_id, "name": tag_name, "reason": "id_fixed"})
                continue

            # 全新插入，指定 ID
            db.execute(
                __import__('sqlalchemy').text(
                    "INSERT INTO tags (id, name) VALUES (:id, :name)"
                ),
                {"id": tag_id, "name": tag_name}
            )
            db.commit()
            created.append({"id": tag_id, "name": tag_name})

        return {"created": created, "updated": updated, "skipped": skipped}

    def syncSystemTags(self, db: Session):
        """同步系统标签：
        标签 20（最新上架）= 7天内上架的任务
        标签 22（最多播放）= 播放量 Top 10
        """
        tag_20 = db.query(Tag).filter(Tag.id == 20).first()
        tag_22 = db.query(Tag).filter(Tag.id == 22).first()

        if not tag_20 and not tag_22:
            return {"message": "标签 20/22 不存在，请先执行 marketing-tags-init"}

        result = {}

        if tag_20:
            # 7天内上架且 status=1 的任务
            seven_days_ago = datetime.now() - timedelta(days=7)
            recent_tasks = db.query(DataMarketTask).filter(
                DataMarketTask.status == 1,
                DataMarketTask.published_at >= seven_days_ago
            ).all()

            # 替换标签 20 的任务关联
            tag_20.tasks.clear()
            for task in recent_tasks:
                tag_20.tasks.append(task)
            result["tag_20_count"] = len(recent_tasks)

        if tag_22:
            # 播放量 Top 10（仅包含已上传视频的任务）
            top_tasks = db.query(DataMarketTask).filter(
                DataMarketTask.status == 1,
                DataMarketTask.source_object_key.isnot(None),
                DataMarketTask.source_object_key != ''
            ).order_by(DataMarketTask.view_count.desc()).limit(10).all()

            # 替换标签 22 的任务关联
            tag_22.tasks.clear()
            for task in top_tasks:
                tag_22.tasks.append(task)
            result["tag_22_count"] = len(top_tasks)

        db.commit()
        return result

task_service = TaskService()
