from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FarmBase(BaseModel):
    farm_name: str
    crop_type: str
    area: float
    measurement_unit: str = "Acres"
    village: str
    district: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    boundary_geojson: Optional[str] = None

class FarmCreate(FarmBase):
    pass

class FarmOut(FarmBase):
    id: int
    farmer_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
