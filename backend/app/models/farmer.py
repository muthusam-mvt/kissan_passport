from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Farmer(Base):
    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. KP-FMR-MH-0001
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), index=True, nullable=False)
    village = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    preferred_language = Column(String(20), default="mr", nullable=False) # e.g., 'hi', 'mr', 'en'
    fpo_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    registration_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="farmer_profile")
    organization = relationship("Organization", back_populates="farmers")
    farms = relationship("Farm", back_populates="farmer", cascade="all, delete-orphan")
    harvests = relationship("Harvest", back_populates="farmer", cascade="all, delete-orphan")
    consents = relationship("Consent", back_populates="farmer", cascade="all, delete-orphan")
