from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from app.db.session import IntegerDateTime

Base = declarative_base()

task_category_association = Table(
    "_CategoryToDataMarketTask",
    Base.metadata,
    Column("A", Integer, ForeignKey("data_market_task.id")),
    Column("B", Integer, ForeignKey("data_market_task_category.id"))
)

task_tag_association = Table(
    "_DataMarketTaskToTag",
    Base.metadata,
    Column("A", Integer, ForeignKey("data_market_task.id")),
    Column("B", Integer, ForeignKey("data_market_task_tag.id"))
)

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class Announcement(Base):
    __tablename__ = "announcements"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    priority = Column(Integer, default=0)
    status = Column(String, default="draft")
    publish_date = Column(DateTime)
    expire_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(String)
    category = Column(String)
    price = Column(Integer)
    image_url = Column(String)
    status = Column(String, default="draft")
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class DataMarketInquiry(Base):
    __tablename__ = "data_market_inquiries"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_no = Column("orderNo", String, unique=True, default="")
    status = Column(Integer, default=0)
    
    company = Column(String, nullable=False)
    contact_name = Column("contact_name", String)
    contact = Column(String, nullable=False)
    email = Column(String, nullable=False)
    industry = Column(String, default="无")
    
    service_type = Column("service_type", String, default="general")
    is_labeled = Column("is_labeled", String, default="no")
    
    transfer_method = Column("transfer_method", String)
    delivery_time = Column("delivery_time", String)
    urgent_desc = Column("urgent_desc", String)
    comments = Column(String)
    
    estimated_volume = Column("estimated_volume", Float)
    service_fee = Column("service_fee", Float)
    delivery_fee = Column("delivery_fee", Float)
    deposit_fee = Column("deposit_fee", Float)
    total_price = Column("total_price", Float)
    
    cart_items = Column("cart_items", String)
    created_at = Column("created_at", IntegerDateTime, default=datetime.now)
    updated_at = Column("updated_at", IntegerDateTime, default=datetime.now, onupdate=datetime.now)
    completed_at = Column("completed_at", IntegerDateTime)

class Category(Base):
    __tablename__ = "data_market_task_category"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    parent_id = Column("parentId", Integer, ForeignKey("data_market_task_category.id"))
    
    parent = relationship("Category", remote_side=[id], back_populates="children")
    children = relationship("Category", back_populates="parent")

class Tag(Base):
    __tablename__ = "data_market_task_tag"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)

class DataMarketTask(Base):
    __tablename__ = "data_market_task"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    uid = Column(String, unique=True, nullable=False)
    sku = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    desc = Column(String)
    duration = Column(Integer, nullable=False)
    operation_type = Column("operationType", String, nullable=False)
    demand_count = Column("demandCount", Integer, nullable=False)
    image = Column(String, nullable=False)
    status = Column(Integer, default=1)
    operate_steps = Column("operateSteps", String, default="[]")
    view_count = Column("viewCount", Integer, default=0)
    published_at = Column("publishedAt", IntegerDateTime)
    created_at = Column("createdAt", IntegerDateTime, default=datetime.now)
    updated_at = Column("updatedAt", IntegerDateTime, default=datetime.now, onupdate=datetime.now)
    source_object_key = Column("source_object_key", String)
    tenant_id = Column("tenantId", String)
    
    categories = relationship("Category", secondary=task_category_association, backref="tasks")
    tags = relationship("Tag", secondary=task_tag_association, backref="tasks")
