from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.batch import Batch
from app.models.order import PurchaseOrder, DeliveryStatus
from app.models.audit import AuditLog
from app.schemas.order import OrderCreate, OrderDeliveryUpdate, OrderAcceptance, OrderOut, OrderDispatchRequest

router = APIRouter(prefix="/orders", tags=["Orders"])

def generate_order_id(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(PurchaseOrder).count() + 1
    return f"KP-ORD-{year}-{count:04d}"

def order_to_out(o: PurchaseOrder) -> OrderOut:
    return OrderOut(
        id=o.id,
        order_id=o.order_id,
        buyer_id=o.buyer_id,
        buyer_name=o.buyer.full_name if o.buyer else None,
        batch_id=o.batch_id,
        batch_code=o.batch.batch_id if o.batch else None,
        public_trace_token=o.batch.public_trace_token if o.batch else None,
        crop_name=o.batch.crop_name if o.batch else None,
        requested_quantity=o.requested_quantity,
        agreed_price_per_unit=o.agreed_price_per_unit,
        total_amount=o.total_amount,
        delivery_status=o.delivery_status,
        delivery_notes=o.delivery_notes,
        carrier_name=o.carrier_name,
        vehicle_number=o.vehicle_number,
        waybill_number=o.waybill_number,
        destination_address=o.destination_address,
        acceptance_remarks=o.acceptance_remarks,
        order_date=o.order_date,
        dispatched_date=o.dispatched_date,
        delivered_date=o.delivered_date,
        accepted_date=o.accepted_date
    )

@router.post("/", response_model=OrderOut)
def create_order(
    body: OrderCreate,
    current_user: User = Depends(require_roles([UserRole.BUYER, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    batch = db.query(Batch).filter(Batch.id == body.batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    if body.requested_quantity <= 0:
        raise HTTPException(status_code=400, detail="Requested quantity must be positive")

    if body.requested_quantity > batch.total_quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Requested quantity {body.requested_quantity} exceeds available batch quantity {batch.total_quantity}"
        )

    order_id_str = generate_order_id(db)
    total_amount = round(body.requested_quantity * body.agreed_price_per_unit, 2)

    order = PurchaseOrder(
        order_id=order_id_str,
        buyer_id=current_user.id,
        batch_id=batch.id,
        requested_quantity=body.requested_quantity,
        agreed_price_per_unit=body.agreed_price_per_unit,
        total_amount=total_amount,
        delivery_status=DeliveryStatus.PENDING,
        destination_address=body.destination_address,
        order_date=datetime.utcnow()
    )
    db.add(order)

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="ORDER_CREATED",
        entity_type="PurchaseOrder",
        entity_id=order_id_str,
        details_json=json.dumps({"total_amount": total_amount, "batch_id": batch.batch_id})
    )
    db.add(audit)
    db.commit()
    db.refresh(order)

    return order_to_out(order)

@router.get("/", response_model=List[OrderOut])
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(PurchaseOrder)
    
    if current_user.role == UserRole.BUYER:
        query = query.filter(PurchaseOrder.buyer_id == current_user.id)
    elif current_user.role == UserRole.FPO_ADMIN and current_user.organization_id:
        query = query.join(Batch).filter(Batch.fpo_id == current_user.organization_id)
        
    orders = query.order_by(PurchaseOrder.order_date.desc()).all()
    return [order_to_out(o) for o in orders]

@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order_to_out(order)

@router.put("/{order_id}/delivery", response_model=OrderOut)
def update_delivery_status(
    order_id: int,
    body: OrderDeliveryUpdate,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.delivery_status = body.delivery_status
    if body.delivery_notes:
        order.delivery_notes = body.delivery_notes
    if body.carrier_name:
        order.carrier_name = body.carrier_name
    if body.vehicle_number:
        order.vehicle_number = body.vehicle_number
    if body.waybill_number:
        order.waybill_number = body.waybill_number

    now = datetime.utcnow()
    if body.delivery_status == DeliveryStatus.DISPATCHED:
        order.dispatched_date = now
    elif body.delivery_status == DeliveryStatus.DELIVERED:
        order.delivered_date = now

    audit = AuditLog(
        user_id=current_user.id,
        action="ORDER_DELIVERY_UPDATED",
        entity_type="PurchaseOrder",
        entity_id=order.order_id,
        details_json=json.dumps({
            "status": body.delivery_status.value,
            "vehicle": body.vehicle_number,
            "waybill": body.waybill_number
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(order)
    return order_to_out(order)



@router.put("/{order_id}/acceptance", response_model=OrderOut)
def accept_or_reject_order(
    order_id: int,
    body: OrderAcceptance,
    current_user: User = Depends(require_roles([UserRole.BUYER, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if current_user.role == UserRole.BUYER and order.buyer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to confirm this order")

    now = datetime.utcnow()
    if body.accepted:
        order.delivery_status = DeliveryStatus.ACCEPTED
        order.accepted_date = now
    else:
        order.delivery_status = DeliveryStatus.REJECTED

    if body.notes:
        order.acceptance_remarks = body.notes

    audit = AuditLog(
        user_id=current_user.id,
        action="ORDER_ACCEPTED" if body.accepted else "ORDER_REJECTED",
        entity_type="PurchaseOrder",
        entity_id=order.order_id,
        details_json=json.dumps({"accepted": body.accepted, "remarks": body.notes})
    )
    db.add(audit)
    db.commit()
    db.refresh(order)
    return order_to_out(order)



@router.put("/{order_id}/dispatch", response_model=OrderOut)
def dispatch_order(
    order_id: int,
    body: OrderDispatchRequest,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.delivery_status = DeliveryStatus.DISPATCHED
    order.dispatched_date = datetime.utcnow()
    if body.carrier_name:
        order.carrier_name = body.carrier_name
    if body.vehicle_number:
        order.vehicle_number = body.vehicle_number
    if body.waybill_number:
        order.waybill_number = body.waybill_number
    if body.delivery_notes:
        order.delivery_notes = body.delivery_notes

    audit = AuditLog(
        user_id=current_user.id,
        action="CONSIGNMENT_DISPATCHED",
        entity_type="PurchaseOrder",
        entity_id=order.order_id,
        details_json=json.dumps({
            "carrier": order.carrier_name,
            "vehicle": order.vehicle_number,
            "waybill": order.waybill_number
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(order)
    return order_to_out(order)

@router.post("/{order_id}/accept", response_model=OrderOut)
def confirm_order_acceptance(
    order_id: int,
    body: OrderAcceptance,
    current_user: User = Depends(require_roles([UserRole.BUYER, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.delivery_status = DeliveryStatus.ACCEPTED
    order.accepted_date = datetime.utcnow()
    remarks = body.acceptance_remarks or body.notes or "Lab quality verification accepted."
    order.acceptance_remarks = remarks

    audit = AuditLog(
        user_id=current_user.id,
        action="DELIVERY_ACCEPTED",
        entity_type="PurchaseOrder",
        entity_id=order.order_id,
        details_json=json.dumps({"remarks": remarks})
    )
    db.add(audit)
    db.commit()
    db.refresh(order)
    return order_to_out(order)
