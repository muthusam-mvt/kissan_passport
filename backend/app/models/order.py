import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class DeliveryStatus(str, enum.Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    DISPATCHED = "DISPATCHED"
    DELIVERED = "DELIVERED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. KP-ORD-2026-0001
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False)
    
    requested_quantity = Column(Float, nullable=False)
    agreed_price_per_unit = Column(Float, nullable=False) # In INR per Quintal/Kg
    total_amount = Column(Float, nullable=False)
    
    delivery_status = Column(Enum(DeliveryStatus), default=DeliveryStatus.PENDING, nullable=False)
    delivery_notes = Column(Text, nullable=True)
    
    # Detailed logistics fields
    carrier_name = Column(String(100), nullable=True) # e.g. "Sahyadri Agro Transport"
    vehicle_number = Column(String(50), nullable=True) # e.g. "MH-12-Q-4521"
    waybill_number = Column(String(50), nullable=True) # e.g. "WB-2026-98124"
    destination_address = Column(Text, nullable=True)
    acceptance_remarks = Column(Text, nullable=True)
    
    order_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    dispatched_date = Column(DateTime, nullable=True)
    delivered_date = Column(DateTime, nullable=True)
    accepted_date = Column(DateTime, nullable=True)

    # Relationships
    buyer = relationship("User", foreign_keys=[buyer_id])
    batch = relationship("Batch", back_populates="orders")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
