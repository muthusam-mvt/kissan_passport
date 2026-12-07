from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class FarmerBase(BaseModel):
    full_name: str
    phone_number: str
    village: str
    district: str
    state: str
    preferred_language: str = "mr"
    fpo_id: Optional[int] = None

class FarmerCreate(FarmerBase):
    pass

class FarmerUpdate(BaseModel):
    full_name: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    preferred_language: Optional[str] = None

class FarmerOut(FarmerBase):
    id: int
    farmer_id: str
    user_id: int
    registration_date: datetime
    organization_name: Optional[str] = None

    class Config:
        from_attributes = True

class FarmerDashboardStats(BaseModel):
    total_farms: int
    total_harvest_quantity: float
    measurement_unit: str = "Quintals"
    pending_verification_count: int
    verified_harvest_count: int
    recent_payments_total: float
