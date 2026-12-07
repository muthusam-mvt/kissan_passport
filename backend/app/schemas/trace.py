from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class TraceOriginFarmer(BaseModel):
    farmer_display_name: str  # Anonymized / privacy-preserved (e.g. "Ramesh P.") or withheld per consent
    village: Optional[str] = None  # Redacted if FARM_LOCATION consent revoked
    district: str
    state: str
    crop: str
    variety: Optional[str] = None
    harvest_date: Optional[str] = None
    harvest_month_year: str
    quality_grade: Optional[str] = None
    is_verified: bool = False
    consent_status: str = "GRANTED"


class TraceTimelineEvent(BaseModel):
    stage: str  # "HARVEST_RECORDED", "FPO_VERIFIED", "BATCH_AGGREGATED", "ORDER_PLACED", "DISPATCHED", "DELIVERED"
    title: str
    description: str
    timestamp: datetime
    location: str
    verified: bool = True


class PublicBatchTraceResponse(BaseModel):
    batch_id: str
    public_token: str
    public_trace_url: Optional[str] = None
    crop_name: str
    variety: Optional[str] = None
    product_category: str = "Agricultural Produce"
    quality_grade: Optional[str] = None
    verification_status: str = "VERIFIED"  # VERIFIED, PARTIALLY_VERIFIED, UNVERIFIED
    is_verified: bool = True
    verification_remarks: Optional[str] = None
    total_quantity: float
    measurement_unit: str
    fpo_name: str
    fpo_code: Optional[str] = None
    origin_region: str
    harvest_period: str
    harvest_dates: List[str] = []
    created_at: datetime
    updated_at: Optional[datetime] = None
    status: str
    contributing_farms_count: int
    origins: List[TraceOriginFarmer] = []
    timeline: List[TraceTimelineEvent] = []
    verification_badge: str = "FPO Quality Verified & Geo-Tagged"
    cryptographic_hash: Optional[str] = None
    hash_algorithm: str = "SHA-256"
    is_hash_verified: bool = False
    qr_code_id: Optional[str] = None
    qr_status: str = "ACTIVE"
    qr_issued_at: Optional[datetime] = None
    scan_count: int = 0
    is_traceable: bool = True
