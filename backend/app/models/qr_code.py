import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class QRStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    REVOKED = "REVOKED"
    DISABLED = "DISABLED"


class QRCodeRecord(Base):
    """Persists generated QR codes and preserves their association to batches."""
    __tablename__ = "qr_codes"

    id = Column(Integer, primary_key=True, index=True)
    qr_code_id = Column(String(50), unique=True, index=True, nullable=False)  # e.g. KP-QR-2026-0001
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=False, index=True)
    token = Column(String(64), unique=True, index=True, nullable=False)
    target_url = Column(String(500), nullable=False)
    image_path = Column(String(255), nullable=True)
    svg_path = Column(String(255), nullable=True)
    status = Column(Enum(QRStatus), default=QRStatus.ACTIVE, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    regenerated_from_id = Column(Integer, ForeignKey("qr_codes.id"), nullable=True)
    reason = Column(Text, nullable=True)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    revoked_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    revoked_at = Column(DateTime, nullable=True)
    scan_count = Column(Integer, default=0, nullable=False)
    last_scanned_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    batch = relationship("Batch", back_populates="qr_codes")
    creator = relationship("User", foreign_keys=[created_by_user_id])
    revoker = relationship("User", foreign_keys=[revoked_by_user_id])
