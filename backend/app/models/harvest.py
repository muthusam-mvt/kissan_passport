import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class HarvestStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PENDING_SYNC = "PENDING_SYNC"
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"

class Harvest(Base):
    __tablename__ = "harvests"

    id = Column(Integer, primary_key=True, index=True)
    harvest_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. KP-HRV-2026-0001
    idempotency_key = Column(String(100), unique=True, index=True, nullable=False) # UUID from mobile device
    farmer_id = Column(Integer, ForeignKey("farmers.id"), nullable=False)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    
    crop_name = Column(String(100), nullable=False) # e.g. Soybean
    variety = Column(String(100), nullable=True)   # e.g. JS 335
    quantity = Column(Float, nullable=False)
    measurement_unit = Column(String(20), default="Quintals", nullable=False) # Quintals, Kilograms, Tonnes
    harvest_date = Column(DateTime, nullable=False)
    
    # GPS and field evidence
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    photos_json = Column(Text, default="[]", nullable=False) # JSON list of image URLs/paths
    notes = Column(Text, nullable=True)
    
    # Status and timestamps
    status = Column(Enum(HarvestStatus), default=HarvestStatus.SUBMITTED, nullable=False)
    device_timestamp = Column(DateTime, nullable=False)
    server_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Verification details (FPO)
    quality_grade = Column(String(20), nullable=True) # e.g. Grade A, Grade B, Premium
    verification_remarks = Column(Text, nullable=True)
    verified_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    
    # Batch allocation tracking
    allocated_quantity = Column(Float, default=0.0, nullable=False) # To prevent double allocation

    # Relationships
    farmer = relationship("Farmer", back_populates="harvests")
    farm = relationship("Farm", back_populates="harvests")
    verifier = relationship("User", foreign_keys=[verified_by_user_id])
    batch_items = relationship("BatchHarvestItem", back_populates="harvest")
