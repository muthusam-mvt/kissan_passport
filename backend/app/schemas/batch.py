from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.batch import BatchStatus


class HarvestAllocationInput(BaseModel):
    harvest_id: int
    quantity: float


class BatchCreate(BaseModel):
    crop_name: str
    variety: Optional[str] = None
    quality_grade: str = "Grade A"
    measurement_unit: str = "Quintals"
    allocations: List[HarvestAllocationInput]
    idempotency_key: Optional[str] = None


class BatchHarvestItemOut(BaseModel):
    harvest_id: str
    farmer_name: str
    village: str
    district: str
    allocated_quantity: float
    measurement_unit: str


class BatchHashProof(BaseModel):
    batch_id: str
    cryptographic_hash: str
    algorithm: str = "SHA-256"
    merkle_components: List[str]
    anchored_at: datetime
    is_valid: bool = True


class QRRegenerateRequest(BaseModel):
    reason: str


class QRStatusUpdateRequest(BaseModel):
    status: str  # ACTIVE, DISABLED, REVOKED
    reason: Optional[str] = None


class QRCodeOut(BaseModel):
    qr_code_id: str
    batch_id: int
    batch_code: str
    token: str
    target_url: str
    svg_url: str
    png_url: str
    printable_png_url: str
    status: str
    version: int
    reason: Optional[str] = None
    scan_count: int = 0
    last_scanned_at: Optional[datetime] = None
    revoked_at: Optional[datetime] = None
    created_at: datetime


class BatchOut(BaseModel):
    id: int
    batch_id: str
    fpo_id: int
    fpo_name: Optional[str] = None
    crop_name: str
    variety: Optional[str] = None
    total_quantity: float
    measurement_unit: str
    quality_grade: str
    status: BatchStatus
    public_trace_token: str
    public_trace_url: Optional[str] = None
    qr_code_id: Optional[str] = None
    qr_status: Optional[str] = "ACTIVE"
    qr_svg_url: Optional[str] = None
    qr_png_url: Optional[str] = None
    qr_scan_count: int = 0
    cryptographic_hash: Optional[str] = None
    created_at: datetime
    contributing_farmers_count: int = 0
    items: List[BatchHarvestItemOut] = []

    class Config:
        from_attributes = True
