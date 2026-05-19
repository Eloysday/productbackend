from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List, Any
from datetime import datetime
import json

CDN_BASE_URL = "https://data-market-qa.tos-cn-beijing.volces.com/"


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
    model_config = ConfigDict(populate_by_name=True)

    item_id: str = Field(..., alias="itemId", description="商品SKU")
    volume: Optional[float] = Field(None, alias="adjustedVolume", description="调整交付量")


class InquiryMultiItemVolumeUpdate(BaseModel):
    itemsToUpdate: List[dict] = Field(..., alias="itemsToUpdate", description="商品交付量列表")


class InquiryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    orderNo: str = Field(alias="order_no")
    status: int
    company: str
    contactName: Optional[str] = Field(None, alias="contact_name")
    contact: str
    email: str
    industry: str
    serviceType: str = Field(alias="service_type")
    isLabeled: str = Field(alias="is_labeled")
    transferMethod: Optional[str] = Field(None, alias="transfer_method")
    deliveryTime: Optional[str] = Field(None, alias="delivery_time")
    urgentDesc: Optional[str] = Field(None, alias="urgent_desc")
    comments: Optional[str] = None
    estimatedVolume: Optional[float] = Field(None, alias="estimated_volume")
    serviceFee: Optional[float] = Field(None, alias="service_fee")
    deliveryFee: Optional[float] = Field(None, alias="delivery_fee")
    depositFee: Optional[float] = Field(None, alias="deposit_fee")
    totalPrice: Optional[float] = Field(None, alias="total_price")
    cartItems: Optional[List[dict]] = Field(None, alias="cart_items")
    createdAt: datetime = Field(alias="created_at")
    updatedAt: datetime = Field(alias="updated_at")
    completedAt: Optional[datetime] = Field(None, alias="completed_at")

    @field_validator("cartItems", mode="before")
    @classmethod
    def parse_cart_items(cls, v: Any) -> Optional[List[dict]]:
        if v is None:
            return None
        if isinstance(v, str):
            try:
                items = json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return None
        elif isinstance(v, list):
            items = v
        else:
            return None

        for item in items:
            if isinstance(item, dict) and "image" in item:
                img = item["image"]
                if img and isinstance(img, str) and not img.startswith("http"):
                    item["image"] = CDN_BASE_URL + img

        return items
