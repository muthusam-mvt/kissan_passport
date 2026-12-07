from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class Farm(Base):
    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"), nullable=False)
    farm_name = Column(String(100), nullable=False)
    crop_type = Column(String(100), nullable=False) # e.g. Soybean, Cotton, Wheat
    area = Column(Float, nullable=False)
    measurement_unit = Column(String(20), default="Acres", nullable=False) # Acres, Hectares, Guntha
    village = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    boundary_geojson = Column(Text, nullable=True) # GeoJSON polygon if captured
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    farmer = relationship("Farmer", back_populates="farms")
    harvests = relationship("Harvest", back_populates="farm")
