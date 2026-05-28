from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.models import DataMarketInquiry
from app.schemas.inquiry import InquiryCreate, InquiryResponse
from datetime import datetime
import uuid
import json

class InquiryService:
    def create(self, db: Session, payload: InquiryCreate):
        order_no = str(uuid.uuid4()).replace('-', '')[:16]
        
        new_inquiry = DataMarketInquiry(
            order_no=order_no,
            status=0,
            company=payload.company,
            contact_name=payload.contact_name,
            contact=payload.contact,
            email=payload.email,
            industry=payload.industry,
            service_type=payload.service_type,
            is_labeled=payload.is_labeled,
            transfer_method=payload.transfer_method,
            delivery_time=payload.delivery_time,
            urgent_desc=payload.urgent_desc,
            comments=payload.comments,
            estimated_volume=payload.estimated_volume,
            service_fee=payload.service_fee,
            delivery_fee=payload.delivery_fee,
            deposit_fee=payload.deposit_fee,
            total_price=payload.total_price,
            cart_items=payload.cart_items
        )
        
        db.add(new_inquiry)
        db.commit()
        db.refresh(new_inquiry)

        return InquiryResponse.model_validate(new_inquiry).model_dump(mode="json")
    
    def _nonStatusConditions(self, filters: dict) -> list:
        """除 status 以外的筛选子句。提取出来让 status_count 和列表共用同一份基础，
        避免双写漂移。"""
        conditions = []
        if filters.get("order_no"):
            conditions.append(DataMarketInquiry.order_no.contains(filters["order_no"]))
        if filters.get("phone"):
            conditions.append(DataMarketInquiry.contact.contains(filters["phone"]))
        if filters.get("company"):
            conditions.append(DataMarketInquiry.company.contains(filters["company"]))
        if filters.get("email"):
            conditions.append(DataMarketInquiry.email.contains(filters["email"]))
        if filters.get("start_date"):
            conditions.append(DataMarketInquiry.created_at >= filters["start_date"])
        if filters.get("end_date"):
            conditions.append(DataMarketInquiry.created_at <= filters["end_date"])
        return conditions

    def getList(self, db: Session, current: int = 1, size: int = 10, filters: dict = {}):
        skip = (current - 1) * size

        base_conditions = self._nonStatusConditions(filters)

        # 列表 / total：在非 status 筛选基础上叠加 status（如有）
        conditions = list(base_conditions)
        if filters.get("status") is not None:
            conditions.append(DataMarketInquiry.status == filters["status"])

        query = db.query(DataMarketInquiry).filter(*conditions)
        total = (
            db.query(func.count(DataMarketInquiry.id)).filter(*conditions).scalar() or 0
        )

        inquiries = (
            query.order_by(DataMarketInquiry.created_at.desc())
            .offset(skip)
            .limit(size)
            .all()
        )

        # status_count：基于非 status 筛选 GROUP BY status 一次拿到各状态 tab 计数，
        # 省掉前端为每个 tab 各发一个 count 请求
        status_rows = (
            db.query(DataMarketInquiry.status, func.count(DataMarketInquiry.id))
            .filter(*base_conditions)
            .group_by(DataMarketInquiry.status)
            .all()
        )
        status_counts_map = {s: c for s, c in status_rows}
        status_count = {str(s): int(status_counts_map.get(s, 0)) for s in range(5)}
        status_count["all"] = int(sum(status_counts_map.values()))

        items = [InquiryResponse.model_validate(item).model_dump(mode="json") for item in inquiries]
        return {
            "total": total,
            "current": current,
            "size": size,
            "items": items,
            "status_count": status_count,
        }
    
    def getAll(self, db: Session):
        inquiries = db.query(DataMarketInquiry)\
            .order_by(DataMarketInquiry.created_at.desc())\
            .all()
        return [InquiryResponse.model_validate(item).model_dump(mode="json") for item in inquiries]
    
    def updateStatus(self, db: Session, id: int, status: int):
        inquiry = db.query(DataMarketInquiry).filter(DataMarketInquiry.id == id).first()
        if not inquiry:
            return None

        inquiry.status = status
        if status == 3:
            inquiry.completed_at = datetime.now()

        db.commit()
        db.refresh(inquiry)

        return InquiryResponse.model_validate(inquiry).model_dump(mode="json")
    
    def getItemVolume(self, db: Session, id: int):
        inquiry = db.query(DataMarketInquiry).filter(DataMarketInquiry.id == id).first()
        if not inquiry:
            return None

        return InquiryResponse.model_validate(inquiry).model_dump(mode="json")

    def updateItemVolume(self, db: Session, id: int, item_id: str, volume: float):
        inquiry = db.query(DataMarketInquiry).filter(DataMarketInquiry.id == id).first()
        if not inquiry:
            return None

        if inquiry.cart_items:
            try:
                cart_items = json.loads(inquiry.cart_items)
                if isinstance(cart_items, list):
                    for item in cart_items:
                        if isinstance(item, dict) and item.get("id") == item_id:
                            item["volume"] = volume
                            break
                    inquiry.cart_items = json.dumps(cart_items)
            except (json.JSONDecodeError, TypeError):
                pass

        db.commit()
        db.refresh(inquiry)

        return InquiryResponse.model_validate(inquiry).model_dump(mode="json")

    def updateMultiItemVolume(self, db: Session, id: int, items: list):
        inquiry = db.query(DataMarketInquiry).filter(DataMarketInquiry.id == id).first()
        if not inquiry:
            return None

        if inquiry.cart_items and isinstance(items, list):
            try:
                cart_items = json.loads(inquiry.cart_items)
                if isinstance(cart_items, list):
                    for update_item in items:
                        item_id = update_item.get("item_id") or update_item.get("itemId")
                        volume = update_item.get("volume") or update_item.get("adjustedVolume")
                        if item_id is not None and volume is not None:
                            for cart_item in cart_items:
                                if isinstance(cart_item, dict) and cart_item.get("id") == item_id:
                                    cart_item["volume"] = volume
                                    break
                    inquiry.cart_items = json.dumps(cart_items)
            except (json.JSONDecodeError, TypeError):
                pass

        db.commit()
        db.refresh(inquiry)

        return InquiryResponse.model_validate(inquiry).model_dump(mode="json")

inquiry_service = InquiryService()
