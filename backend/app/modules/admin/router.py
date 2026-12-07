from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.deps import require_roles
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.harvest import Harvest
from app.models.batch import Batch
from app.models.order import PurchaseOrder
from app.models.payment import Payment, PaymentStatus
from app.models.audit import AuditLog

router = APIRouter(prefix="/admin", tags=["System Administration"])

@router.get("/stats")
def get_system_stats(
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    total_users = db.query(User).count()
    total_farmers = db.query(Farmer).count()
    total_fpos = db.query(Organization).count()
    total_farms = db.query(Farm).count()
    total_acres = db.query(func.coalesce(func.sum(Farm.area), 0.0)).scalar()
    total_harvest_qty = db.query(func.coalesce(func.sum(Harvest.quantity), 0.0)).scalar()
    total_batches = db.query(Batch).count()
    total_orders = db.query(PurchaseOrder).count()
    total_transacted = db.query(func.coalesce(func.sum(PurchaseOrder.total_amount), 0.0)).scalar()
    total_settled_payments = db.query(func.coalesce(func.sum(Payment.amount), 0.0)).filter(
        Payment.status.in_([PaymentStatus.SETTLED, PaymentStatus.RECONCILED])
    ).scalar()

    return {
        "total_users": total_users,
        "total_farmers": total_farmers,
        "total_fpos": total_fpos,
        "total_farms": total_farms,
        "total_acres": round(float(total_acres), 2),
        "total_harvest_quantity_quintals": round(float(total_harvest_qty), 2),
        "total_batches_created": total_batches,
        "total_purchase_orders": total_orders,
        "total_transacted_inr": round(float(total_transacted), 2),
        "total_settled_inr": round(float(total_settled_payments), 2)
    }

@router.get("/users")
def list_system_users(
    role: Optional[UserRole] = None,
    search: Optional[str] = None,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    if search:
        query = query.filter(
            (User.full_name.ilike(f"%{search}%")) |
            (User.phone_number.ilike(f"%{search}%"))
        )
    users = query.order_by(User.created_at.desc()).all()
    results = []
    for u in users:
        farmer_id = u.farmer_profile.farmer_id if u.farmer_profile else None
        org_name = u.organization.name if u.organization else None
        results.append({
            "id": u.id,
            "full_name": u.full_name,
            "phone_number": u.phone_number,
            "email": u.email,
            "role": u.role.value,
            "is_active": u.is_active,
            "created_at": u.created_at,
            "farmer_id": farmer_id,
            "organization_name": org_name
        })
    return results

@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    if target.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate own admin account")
        
    target.is_active = not target.is_active
    db.commit()
    return {"id": target.id, "full_name": target.full_name, "is_active": target.is_active}

@router.get("/audit-logs")
def list_audit_logs(
    limit: int = 50,
    entity_type: Optional[str] = None,
    current_user: User = Depends(require_roles([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog)
    if entity_type:
        query = query.filter(AuditLog.entity_type == entity_type)
    logs = query.order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [{
        "id": l.id,
        "user_id": l.user_id,
        "action": l.action,
        "entity_type": l.entity_type,
        "entity_id": l.entity_id,
        "details": l.details_json,
        "created_at": l.created_at
    } for l in logs]
