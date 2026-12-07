from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.payment import PaymentStatus, BeneficiaryType

class PaymentCreate(BaseModel):
    order_id: int
    beneficiary_type: BeneficiaryType
    beneficiary_id: int
    beneficiary_name: str
    amount: float
    payment_reference: Optional[str] = None
    payment_method: str = "BANK_TRANSFER"
    status: PaymentStatus = PaymentStatus.SETTLED
    is_manual_record: bool = True
    remarks: Optional[str] = None

class PaymentStatusUpdate(BaseModel):
    status: PaymentStatus
    payment_reference: Optional[str] = None
    remarks: Optional[str] = None

class PaymentReconcileRequest(BaseModel):
    payment_id: int
    bank_statement_ref: str # e.g. "HDFC-STMT-202611-BATCH"
    reconciliation_notes: Optional[str] = None

class FarmerDisbursementItem(BaseModel):
    farmer_id: int
    farmer_name: str
    allocated_quantity: float
    rate_per_unit: float
    disbursement_amount: float
    payment_reference: Optional[str] = None

class BulkFarmerDisbursementRequest(BaseModel):
    order_id: int
    fpo_commission_pct: float = 3.0 # FPO service fee deduction
    disbursements: List[FarmerDisbursementItem]

class PaymentOut(BaseModel):
    id: int
    payment_id: str
    order_id: int
    order_code: Optional[str] = None
    beneficiary_type: BeneficiaryType
    beneficiary_id: int
    beneficiary_name: str
    amount: float
    payment_reference: Optional[str] = None
    payment_method: str
    status: PaymentStatus
    payment_date: datetime
    settlement_date: Optional[datetime] = None
    reconciliation_date: Optional[datetime] = None
    reconciliation_notes: Optional[str] = None
    bank_statement_ref: Optional[str] = None
    is_manual_record: bool
    remarks: Optional[str] = None

    class Config:
        from_attributes = True
