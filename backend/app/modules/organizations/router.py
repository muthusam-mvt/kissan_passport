from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.organization import Organization
from app.models.farmer import Farmer
from app.models.harvest import Harvest, HarvestStatus
from app.models.batch import Batch

router = APIRouter(prefix="/organizations", tags=["Organizations"])

@router.get("/")
def list_organizations(db: Session = Depends(get_db)):
    orgs = db.query(Organization).filter(Organization.is_active == True).all()
    results = []
    for org in orgs:
        farmer_count = db.query(Farmer).filter(Farmer.fpo_id == org.id).count()
        batch_count = db.query(Batch).filter(Batch.fpo_id == org.id).count()
        results.append({
            "id": org.id,
            "name": org.name,
            "code": org.code,
            "contact_person": org.contact_person,
            "phone": org.phone,
            "email": org.email,
            "district": org.district,
            "state": org.state,
            "farmer_count": farmer_count,
            "batch_count": batch_count
        })
    return results

@router.get("/{org_id}")
def get_organization(org_id: int, db: Session = Depends(get_db)):
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
        
    farmer_count = db.query(Farmer).filter(Farmer.fpo_id == org.id).count()
    pending_harvests = (
        db.query(Harvest)
        .join(Farmer)
        .filter(Farmer.fpo_id == org.id, Harvest.status == HarvestStatus.SUBMITTED)
        .count()
    )
    batches_count = db.query(Batch).filter(Batch.fpo_id == org.id).count()

    return {
        "id": org.id,
        "name": org.name,
        "code": org.code,
        "contact_person": org.contact_person,
        "phone": org.phone,
        "email": org.email,
        "village": org.village,
        "district": org.district,
        "state": org.state,
        "stats": {
            "total_farmers": farmer_count,
            "pending_harvests_to_verify": pending_harvests,
            "total_batches_created": batches_count
        }
    }
