from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime

class TaskFilter(BaseModel):
    status: Optional[int] = None
    sku: Optional[str] = None
    name: Optional[str] = None
    l1_name: Optional[str] = None
    l2_name: Optional[str] = None
    tags: Optional[List[str]] = []

class TaskCreate(BaseModel):
    sku: str = Field(..., description="商品编号")
    name: str = Field(..., description="商品名称")
    uid: Optional[str] = None
    desc: Optional[str] = "暂无详细描述"
    duration: Optional[int] = 60
    operation_type: Optional[str] = "two_hand"
    demand_count: Optional[int] = Field(None, alias="demandCount", description="需求数量/库存")
    image: Optional[str] = ""
    operate_steps: Optional[List[Any]] = Field([], alias="operateSteps", description="操作步骤")
    category_ids: Optional[List[int]] = Field([], alias="categoryIds", description="分类ID列表")
    tag_ids: Optional[List[int]] = []
    status: Optional[int] = 0
    source_object_key: Optional[str] = Field(None, alias="source_object_key", description="视频上传的 source_object_key")

class TaskUpdate(BaseModel):
    name: Optional[str] = None
    desc: Optional[str] = None
    duration: Optional[int] = None
    demand_count: Optional[int] = Field(None, alias="demandCount")
    operation_type: Optional[str] = Field(None, alias="operationType")
    image: Optional[str] = None
    status: Optional[int] = None
    operate_steps: Optional[List[Any]] = Field(None, alias="operateSteps", description="操作步骤")
    tag_ids: Optional[List[int]] = Field(None, alias="tagIds", description="标签ID列表")
    category_ids: Optional[List[int]] = Field(None, alias="categoryIds", description="分类ID列表")
    source_object_key: Optional[str] = Field(None, alias="source_object_key", description="视频上传的 source_object_key")

class TaskStatusUpdate(BaseModel):
    status: int = Field(..., description="状态值")

class TaskResponse(BaseModel):
    id: int
    uid: str
    sku: str
    name: str
    desc: Optional[str]
    duration: int
    operation_type: str
    demand_count: int
    image: str
    status: int
    operate_steps: List[Any]
    view_count: int
    published_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    l1: List[str]
    l2: List[str]
    tags: List[str]
    video_key: Optional[str]

class TaskListResponse(BaseModel):
    total: int
    current: int
    size: int
    items: List[TaskResponse]

class FilterOptions(BaseModel):
    l1l2: List[dict]
    tags: dict

class LatestTask(BaseModel):
    id: str
    name: str
    category_path: str
    published_at: Optional[datetime]

class BackupShelfRequest(BaseModel):
    taskId: int = Field(..., description="任务ID")
    categoryIds: List[int] = Field(default_factory=list, description="分类ID列表")
    tagIds: List[int] = Field(default_factory=list, description="标签ID列表")
    count: int = Field(..., description="交付数量")
