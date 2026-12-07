import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class ConsentStatus(str, enum.Enum):
    GRANTED = "GRANTED"
    REVOKED = "REVOKED"

class DataCategory(str, enum.Enum):
    HARVEST_RECORDS = "HARVEST_RECORDS"
    FARM_LOCATION = "FARM_LOCATION"
    QUALITY_REPORTS = "QUALITY_REPORTS"
    FINANCIAL_TRANSACTIONS = "FINANCIAL_TRANSACTIONS"

class Consent(Base):
    __tablename__ = "consents"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"), nullable=False)
    recipient_name = Column(String(100), nullable=False) # e.g. "Sahyadri FPO", "AgroSupply Corp"
    recipient_role = Column(String(50), nullable=False) # FPO, BUYER, CONSUMER
    
    data_category = Column(Enum(DataCategory), nullable=False)
    purpose = Column(Text, nullable=False) # e.g. "Produce verification and batch traceability"
    status = Column(Enum(ConsentStatus), default=ConsentStatus.GRANTED, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    revoked_at = Column(DateTime, nullable=True)

    # Relationships
    farmer = relationship("Farmer", back_populates="consents")
