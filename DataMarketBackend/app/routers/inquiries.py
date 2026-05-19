from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.inquiry_service import inquiry_service
from app.schemas.inquiry import InquiryCreate, InquiryStatusUpdate, InquiryItemVolumeUpdate, InquiryMultiItemVolumeUpdate
from app.core.response import successResponse, errorResponse
from typing import Optional

router = APIRouter(prefix="/inquiries", tags=["inquiries"])

@router.get("")
def get_inquiries(
    current: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    order_no: Optional[str] = Query(None, alias="orderNo"),
    phone: Optional[str] = None,
    company: Optional[str] = None,
    email: Optional[str] = None,
    status: Optional[int] = None,
    start_date: Optional[str] = Query(None, alias="startDate"),
    end_date: Optional[str] = Query(None, alias="endDate"),
    tenant_id: Optional[str] = Query(None, alias="tenantId"),
    db: Session = Depends(get_db)
):
    try:
        filters = {
            "order_no": order_no,
            "phone": phone,
            "company": company,
            "email": email,
            "status": status,
            "start_date": start_date,
            "end_date": end_date,
            "tenant_id": tenant_id
        }
        result = inquiry_service.getList(db, current, size, filters)
        return successResponse(result)
    except Exception as e:
        return errorResponse(f"获取询价单列表失败: {str(e)}")

@router.get("/all")
def get_all_inquiries(db: Session = Depends(get_db)):
    try:
        inquiries = inquiry_service.getAll(db)
        return successResponse(inquiries)
    except Exception as e:
        return errorResponse(f"获取所有询价单失败: {str(e)}")

@router.post("")
def create_inquiry(inquiry: InquiryCreate, db: Session = Depends(get_db)):
    try:
        if not inquiry.company or not inquiry.contact:
            return errorResponse("关键联系信息缺失", 400)
        
        new_inquiry = inquiry_service.create(db, inquiry)
        return successResponse(new_inquiry, "订单提交成功")
    except Exception as e:
        return errorResponse(f"提交失败，请重试: {str(e)}")

@router.patch("/{id}")
def update_inquiry_status(id: int, status_update: InquiryStatusUpdate, db: Session = Depends(get_db)):
    try:
        if status_update.status is None:
            return errorResponse("请求body缺少必要参数status", 400)
        
        updated_inquiry = inquiry_service.updateStatus(db, id, status_update.status)
        if not updated_inquiry:
            return errorResponse("询价单不存在", 404)
        
        return successResponse(updated_inquiry, "订单状态更新成功")
    except Exception as e:
        return errorResponse(f"状态更新失败: {str(e)}")

@router.patch("/{id}/item-volume")
def update_item_volume(id: int, update: InquiryItemVolumeUpdate, db: Session = Depends(get_db)):
    try:
        updated_inquiry = inquiry_service.updateItemVolume(db, id, update.item_id, update.volume)
        if not updated_inquiry:
            return errorResponse("询价单不存在", 404)
        
        return successResponse(updated_inquiry)
    except Exception as e:
        return errorResponse(f"更新交付量失败: {str(e)}")

@router.patch("/{id}/mult-item-volume")
def update_multi_item_volume(id: int, update: InquiryMultiItemVolumeUpdate, db: Session = Depends(get_db)):
    try:
        updated_inquiry = inquiry_service.updateMultiItemVolume(db, id, update.itemsToUpdate)
        if not updated_inquiry:
            return errorResponse("询价单不存在", 404)
        
        return successResponse(updated_inquiry)
    except Exception as e:
        return errorResponse(f"批量更新交付量失败: {str(e)}")
