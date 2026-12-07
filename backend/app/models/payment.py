import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class PaymentStatus(str, enum.Enum):
    CREATED = "CREATED"
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SETTLED = "SETTLED"
    RECONCILED = "RECONCILED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class BeneficiaryType(str, enum.Enum):
    FPO = "FPO"
    FARMER = "FARMER"

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    payment_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. KP-PAY-2026-0001
    order_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=False)
    
    beneficiary_type = Column(Enum(BeneficiaryType), default=BeneficiaryType.FPO, nullable=False)
    beneficiary_id = Column(Integer, nullable=False) # FPO ID or Farmer ID
    beneficiary_name = Column(String(100), nullable=False)
    
    amount = Column(Float, nullable=False) # INR
    payment_reference = Column(String(100), nullable=True) # e.g. UTR / Bank Ref / Cheque No
    payment_method = Column(String(50), default="BANK_TRANSFER", nullable=False) # UPI, NEFT, RTGS, CHEQUE, CASH
    
    status = Column(Enum(PaymentStatus), default=PaymentStatus.CREATED, nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    settlement_date = Column(DateTime, nullable=True)
    
    # Reconciliation & audit tracking
    reconciliation_date = Column(DateTime, nullable=True)
    reconciled_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    reconciliation_notes = Column(Text, nullable=True)
    bank_statement_ref = Column(String(100), nullable=True)
    
    is_manual_record = Column(Boolean, default=True, nullable=False) # True = recorded manually, False = payment gateway
    remarks = Column(Text, nullable=True)

    # Relationships
    order = relationship("PurchaseOrder", back_populates="payments")
    reconciler = relationship("User", foreign_keys=[reconciled_by_user_id])
