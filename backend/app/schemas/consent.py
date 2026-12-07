from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.consent import ConsentStatus, DataCategory

class ConsentCreate(BaseModel):
    recipient_name: str
    recipient_role: str
    data_category: DataCategory
    purpose: str

class ConsentStatusUpdate(BaseModel):
    status: ConsentStatus

class ConsentOut(BaseModel):
    id: int
    farmer_id: int
    recipient_name: str
    recipient_role: str
    data_category: DataCategory
    purpose: str
    status: ConsentStatus
    created_at: datetime
    revoked_at: Optional[datetime] = None

    class Config:
        from_attributes = True
