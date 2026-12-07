from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.order import PurchaseOrder
from app.models.payment import Payment, PaymentStatus, BeneficiaryType
from app.models.farmer import Farmer
from app.models.audit import AuditLog
from app.schemas.payment import (
    PaymentCreate, PaymentStatusUpdate, PaymentOut,
    PaymentReconcileRequest, BulkFarmerDisbursementRequest
)

router = APIRouter(prefix="/payments", tags=["Payments"])

def generate_payment_id(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(Payment).count() + 1
    return f"KP-PAY-{year}-{count:04d}"

def payment_to_out(p: Payment) -> PaymentOut:
    return PaymentOut(
        id=p.id,
        payment_id=p.payment_id,
        order_id=p.order_id,
        order_code=p.order.order_id if p.order else None,
        beneficiary_type=p.beneficiary_type,
        beneficiary_id=p.beneficiary_id,
        beneficiary_name=p.beneficiary_name,
        amount=p.amount,
        payment_reference=p.payment_reference,
        payment_method=p.payment_method,
        status=p.status,
        payment_date=p.payment_date,
        settlement_date=p.settlement_date,
        reconciliation_date=p.reconciliation_date,
        reconciliation_notes=p.reconciliation_notes,
        bank_statement_ref=p.bank_statement_ref,
        is_manual_record=p.is_manual_record,
        remarks=p.remarks
    )

@router.post("/", response_model=PaymentOut)
def record_payment(
    body: PaymentCreate,
    current_user: User = Depends(require_roles([UserRole.BUYER, UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == body.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    payment_id_str = generate_payment_id(db)
    settlement_date = datetime.utcnow() if body.status in [PaymentStatus.SETTLED, PaymentStatus.RECONCILED] else None

    payment = Payment(
        payment_id=payment_id_str,
        order_id=body.order_id,
        beneficiary_type=body.beneficiary_type,
        beneficiary_id=body.beneficiary_id,
        beneficiary_name=body.beneficiary_name,
        amount=body.amount,
        payment_reference=body.payment_reference,
        payment_method=body.payment_method,
        status=body.status,
        payment_date=datetime.utcnow(),
        settlement_date=settlement_date,
        is_manual_record=body.is_manual_record,
        remarks=body.remarks
    )
    db.add(payment)

    audit = AuditLog(
        user_id=current_user.id,
        action="PAYMENT_RECORDED",
        entity_type="Payment",
        entity_id=payment_id_str,
        details_json=json.dumps({
            "amount": body.amount,
            "status": body.status.value,
            "beneficiary": body.beneficiary_name,
            "is_manual": body.is_manual_record
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(payment)

    return payment_to_out(payment)

@router.post("/reconcile", response_model=PaymentOut)
def reconcile_payment(
    body: PaymentReconcileRequest,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Reconciles a recorded payment with actual bank statements and settlement proofs."""
    payment = db.query(Payment).filter(Payment.id == body.payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment record not found")

    payment.status = PaymentStatus.RECONCILED
    payment.reconciliation_date = datetime.utcnow()
    payment.reconciled_by_user_id = current_user.id
    payment.bank_statement_ref = body.bank_statement_ref
    payment.reconciliation_notes = body.reconciliation_notes
    if not payment.settlement_date:
        payment.settlement_date = datetime.utcnow()

    audit = AuditLog(
        user_id=current_user.id,
        action="PAYMENT_RECONCILED",
        entity_type="Payment",
        entity_id=payment.payment_id,
        details_json=json.dumps({
            "bank_ref": body.bank_statement_ref,
            "notes": body.reconciliation_notes
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(payment)

    return payment_to_out(payment)

@router.post("/disburse-farmers", response_model=List[PaymentOut])
def bulk_disburse_farmers(
    body: BulkFarmerDisbursementRequest,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Records proportionate payments to contributing farmers from an order settlement."""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == body.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")

    created_payments = []
    for item in body.disbursements:
        pay_id = generate_payment_id(db)
        p = Payment(
            payment_id=pay_id,
            order_id=order.id,
            beneficiary_type=BeneficiaryType.FARMER,
            beneficiary_id=item.farmer_id,
            beneficiary_name=item.farmer_name,
            amount=round(item.disbursement_amount, 2),
            payment_reference=item.payment_reference or f"IMPS-DISBURSE-{datetime.utcnow().strftime('%Y%m%d%H%M')}",
            payment_method="BANK_TRANSFER",
            status=PaymentStatus.SETTLED,
            payment_date=datetime.utcnow(),
            settlement_date=datetime.utcnow(),
            is_manual_record=True,
            remarks=f"Farmer harvest payout for {item.allocated_quantity} Qtl @ Rs {item.rate_per_unit} (net of {body.fpo_commission_pct}% FPO handling)"
        )
        db.add(p)
        created_payments.append(p)

    db.commit()
    for p in created_payments:
        db.refresh(p)

    return [payment_to_out(p) for p in created_payments]

@router.get("/", response_model=List[PaymentOut])
def list_payments(
    beneficiary_type: Optional[BeneficiaryType] = None,
    order_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Payment)

    if current_user.role == UserRole.FARMER:
        if not current_user.farmer_profile:
            return []
        query = query.filter(
            Payment.beneficiary_type == BeneficiaryType.FARMER,
            Payment.beneficiary_id == current_user.farmer_profile.id
        )
    elif current_user.role == UserRole.FPO_ADMIN and current_user.organization_id:
        query = query.filter(
            Payment.beneficiary_type == BeneficiaryType.FPO,
            Payment.beneficiary_id == current_user.organization_id
        )
    elif current_user.role == UserRole.BUYER:
        query = query.join(PurchaseOrder).filter(PurchaseOrder.buyer_id == current_user.id)

    if beneficiary_type:
        query = query.filter(Payment.beneficiary_type == beneficiary_type)
    if order_id:
        query = query.filter(Payment.order_id == order_id)

    payments = query.order_by(Payment.payment_date.desc()).all()
    return [payment_to_out(p) for p in payments]
