from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.harvest import HarvestStatus

class HarvestBase(BaseModel):
    farm_id: int
    crop_name: str
    variety: Optional[str] = None
    quantity: float
    measurement_unit: str = "Quintals"
    harvest_date: datetime
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    photos: List[str] = []
    notes: Optional[str] = None

class HarvestCreate(HarvestBase):
    idempotency_key: str
    device_timestamp: datetime

class HarvestSyncItem(HarvestCreate):
    pass

class HarvestSyncRequest(BaseModel):
    items: List[HarvestSyncItem]

class HarvestSyncResponse(BaseModel):
    synced_count: int
    failed_count: int
    acknowledged_keys: List[str]
    errors: List[dict] = []

class HarvestVerifyRequest(BaseModel):
    approved: bool
    quality_grade: Optional[str] = "Grade A"
    verification_remarks: Optional[str] = None

class HarvestOut(HarvestBase):
    id: int
    harvest_id: str
    farmer_id: int
    farmer_name: Optional[str] = None
    farm_name: Optional[str] = None
    idempotency_key: str
    status: HarvestStatus
    device_timestamp: datetime
    server_timestamp: datetime
    quality_grade: Optional[str] = None
    verification_remarks: Optional[str] = None
    verified_by_user_id: Optional[int] = None
    verified_at: Optional[datetime] = None
    allocated_quantity: float
    available_quantity: float = 0.0
    batch_id: Optional[str] = None
    public_trace_token: Optional[str] = None
    public_trace_url: Optional[str] = None
    qr_status: Optional[str] = None

    class Config:
        from_attributes = True
