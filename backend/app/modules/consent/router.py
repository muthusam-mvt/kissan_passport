from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.consent import Consent, ConsentStatus
from app.schemas.consent import ConsentCreate, ConsentStatusUpdate, ConsentOut

router = APIRouter(prefix="/consents", tags=["Consent Management"])

@router.get("/", response_model=List[ConsentOut])
def list_consents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Consent)
    if current_user.role == UserRole.FARMER:
        if not current_user.farmer_profile:
            return []
        query = query.filter(Consent.farmer_id == current_user.farmer_profile.id)
    return query.order_by(Consent.created_at.desc()).all()

@router.post("/", response_model=ConsentOut)
def grant_consent(
    body: ConsentCreate,
    current_user: User = Depends(require_roles([UserRole.FARMER])),
    db: Session = Depends(get_db)
):
    farmer = current_user.farmer_profile
    if not farmer:
        raise HTTPException(status_code=400, detail="Farmer profile not found")

    consent = Consent(
        farmer_id=farmer.id,
        recipient_name=body.recipient_name,
        recipient_role=body.recipient_role,
        data_category=body.data_category,
        purpose=body.purpose,
        status=ConsentStatus.GRANTED,
        created_at=datetime.utcnow()
    )
    db.add(consent)
    db.commit()
    db.refresh(consent)
    return consent

@router.put("/{consent_id}/revoke", response_model=ConsentOut)
def revoke_consent(
    consent_id: int,
    current_user: User = Depends(require_roles([UserRole.FARMER])),
    db: Session = Depends(get_db)
):
    consent = db.query(Consent).filter(Consent.id == consent_id).first()
    if not consent:
        raise HTTPException(status_code=404, detail="Consent record not found")

    if consent.farmer_id != current_user.farmer_profile.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    consent.status = ConsentStatus.REVOKED
    consent.revoked_at = datetime.utcnow()
    db.commit()
    db.refresh(consent)
    return consent
