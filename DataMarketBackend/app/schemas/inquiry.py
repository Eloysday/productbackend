from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class InquiryCreate(BaseModel):
    company: str = Field(..., description="公司名称")
    contact_name: Optional[str] = None
    contact: str = Field(..., description="电话/微信")
    email: str = Field(..., description="企业邮箱")
    industry: Optional[str] = "无"
    tenant_id: Optional[str] = None
    
    service_type: Optional[str] = "general"
    is_labeled: Optional[str] = "no"
    
    transfer_method: Optional[str] = None
    delivery_time: Optional[str] = None
    urgent_desc: Optional[str] = None
    comments: Optional[str] = None
    
    estimated_volume: Optional[float] = None
    service_fee: Optional[float] = None
    delivery_fee: Optional[float] = None
    deposit_fee: Optional[float] = None
    total_price: Optional[float] = None
    
    cart_items: Optional[str] = None

class InquiryStatusUpdate(BaseModel):
    status: int = Field(..., description="状态值")

class InquiryItemVolumeUpdate(BaseModel):
    item_id: int = Field(..., description="商品ID")
    volume: Optional[float] = Field(None, description="交付量")

class InquiryMultiItemVolumeUpdate(BaseModel):
    items: List[dict] = Field(..., description="商品交付量列表")

class InquiryResponse(BaseModel):
    id: int
    order_no: str
    status: int
    tenant_id: Optional[str]
    company: str
    contact_name: Optional[str]
    contact: str
    email: str
    industry: str
    service_type: str
    is_labeled: str
    transfer_method: Optional[str]
    delivery_time: Optional[str]
    urgent_desc: Optional[str]
    comments: Optional[str]
    estimated_volume: Optional[float]
    service_fee: Optional[float]
    delivery_fee: Optional[float]
    deposit_fee: Optional[float]
    total_price: Optional[float]
    cart_items: Optional[str]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
