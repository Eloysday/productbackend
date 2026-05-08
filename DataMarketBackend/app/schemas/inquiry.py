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
    orderNo: str = Field(alias="order_no")
    status: int
    tenant_id: Optional[str]
    company: str
    contact_name: Optional[str]
    contact: str
    email: str
    industry: str
    service_type: str
    is_labeled: str
    transferMethod: Optional[str] = Field(alias="transfer_method")
    deliveryTime: Optional[str] = Field(alias="delivery_time")
    urgentDesc: Optional[str] = Field(alias="urgent_desc")
    comments: Optional[str]
    estimatedVolume: Optional[float] = Field(alias="estimated_volume")
    serviceFee: Optional[float] = Field(alias="service_fee")
    deliveryFee: Optional[float] = Field(alias="delivery_fee")
    depositFee: Optional[float] = Field(alias="deposit_fee")
    totalPrice: Optional[float] = Field(alias="total_price")
    cartItems: Optional[str] = Field(alias="cart_items")
    createdAt: datetime = Field(alias="created_at")
    updatedAt: datetime = Field(alias="updated_at")
    completedAt: Optional[datetime] = Field(alias="completed_at")
    
    class Config:
        populate_by_name = True
