from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.order import DeliveryStatus

class OrderCreate(BaseModel):
    batch_id: int
    requested_quantity: float
    agreed_price_per_unit: float # in INR
    destination_address: Optional[str] = None

class OrderDeliveryUpdate(BaseModel):
    delivery_status: DeliveryStatus
    delivery_notes: Optional[str] = None
    carrier_name: Optional[str] = None
    vehicle_number: Optional[str] = None
    waybill_number: Optional[str] = None

class OrderAcceptance(BaseModel):
    accepted: bool = True
    notes: Optional[str] = None
    acceptance_remarks: Optional[str] = None

class OrderDispatchRequest(BaseModel):
    carrier_name: Optional[str] = "Sahyadri Agro Logistics"
    vehicle_number: Optional[str] = "MH-12-Q-4521"
    waybill_number: Optional[str] = None
    delivery_notes: Optional[str] = None

class OrderOut(BaseModel):
    id: int
    order_id: str
    buyer_id: int
    buyer_name: Optional[str] = None
    batch_id: int
    batch_code: Optional[str] = None
    public_trace_token: Optional[str] = None
    crop_name: Optional[str] = None
    requested_quantity: float
    agreed_price_per_unit: float
    total_amount: float
    delivery_status: DeliveryStatus
    delivery_notes: Optional[str] = None
    carrier_name: Optional[str] = None
    vehicle_number: Optional[str] = None
    waybill_number: Optional[str] = None
    destination_address: Optional[str] = None
    acceptance_remarks: Optional[str] = None
    order_date: datetime
    dispatched_date: Optional[datetime] = None
    delivered_date: Optional[datetime] = None
    accepted_date: Optional[datetime] = None

    class Config:
        from_attributes = True
