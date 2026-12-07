import enum
import uuid
import hashlib
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class BatchStatus(str, enum.Enum):
    CREATED = "CREATED"
    AVAILABLE = "AVAILABLE"
    ALLOCATED = "ALLOCATED"
    DISPATCHED = "DISPATCHED"
    COMPLETED = "COMPLETED"

class Batch(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. KP-BAT-2026-0001
    fpo_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    
    crop_name = Column(String(100), nullable=False)
    variety = Column(String(100), nullable=True)
    total_quantity = Column(Float, nullable=False)
    measurement_unit = Column(String(20), default="Quintals", nullable=False)
    quality_grade = Column(String(20), default="Grade A", nullable=False)
    
    # Public QR verification token (uniquely generated secure random identifier)
    public_trace_token = Column(String(64), unique=True, index=True, default=lambda: uuid.uuid4().hex, nullable=False)
    
    # Cryptographic proof hash (anchors batch state, harvest allocations & timestamps)
    cryptographic_hash = Column(String(64), nullable=True)
    
    status = Column(Enum(BatchStatus), default=BatchStatus.AVAILABLE, nullable=False)
    qr_code_image_path = Column(String(255), nullable=True)
    idempotency_key = Column(String(100), unique=True, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    organization = relationship("Organization", back_populates="batches")
    harvest_items = relationship("BatchHarvestItem", back_populates="batch", cascade="all, delete-orphan")
    orders = relationship("PurchaseOrder", back_populates="batch")
    qr_codes = relationship(
        "QRCodeRecord",
        back_populates="batch",
        cascade="all, delete-orphan",
        order_by="QRCodeRecord.id.desc()"
    )

    def compute_hash(self, items=None) -> str:
        """Computes deterministic SHA-256 batch proof anchoring identity & origins."""
        harvest_items = items if items is not None else self.harvest_items
        items_repr = ",".join(
            sorted([f"{item.harvest_id}:{item.allocated_quantity}" for item in harvest_items])
        )
        created_at_str = self.created_at.isoformat() if self.created_at else ""
        content = f"{self.batch_id}:{self.fpo_id}:{self.crop_name}:{self.total_quantity}:{items_repr}:{created_at_str}"
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

class BatchHarvestItem(Base):
    """Associates specific harvest records (and quantity portions) with a batch."""
    __tablename__ = "batch_harvest_items"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False)
    harvest_id = Column(Integer, ForeignKey("harvests.id"), nullable=False)
    allocated_quantity = Column(Float, nullable=False)

    # Relationships
    batch = relationship("Batch", back_populates="harvest_items")
    harvest = relationship("Harvest", back_populates="batch_items")
