import json
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.harvest import Harvest, HarvestStatus
from app.models.audit import AuditLog
from app.modules.traceability.qr_service import build_trace_url
from app.schemas.harvest import (
    HarvestCreate, HarvestOut, HarvestSyncRequest, HarvestSyncResponse, HarvestVerifyRequest
)

router = APIRouter(prefix="/harvests", tags=["Harvests"])

def generate_harvest_id(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(Harvest).count() + 1
    return f"KP-HRV-{year}-{count:04d}"

def harvest_to_out(h: Harvest) -> HarvestOut:
    photos = []
    try:
        photos = json.loads(h.photos_json) if h.photos_json else []
    except Exception:
        photos = []

    available_qty = max(0.0, h.quantity - h.allocated_quantity)

    linked_batch = None
    if h.batch_items:
        linked_batch = h.batch_items[-1].batch

    batch_code = linked_batch.batch_id if linked_batch else None
    trace_token = None
    trace_url = None
    qr_status = None
    if linked_batch:
        latest_qr = linked_batch.qr_codes[0] if linked_batch.qr_codes else None
        trace_token = latest_qr.token if latest_qr else linked_batch.public_trace_token
        trace_url = latest_qr.target_url if latest_qr else build_trace_url(trace_token)
        qr_status = latest_qr.status.value if latest_qr else "ACTIVE"

    return HarvestOut(
        id=h.id,
        harvest_id=h.harvest_id,
        farmer_id=h.farmer_id,
        farmer_name=h.farmer.full_name if h.farmer else None,
        farm_id=h.farm_id,
        farm_name=h.farm.farm_name if h.farm else None,
        crop_name=h.crop_name,
        variety=h.variety,
        quantity=h.quantity,
        measurement_unit=h.measurement_unit,
        harvest_date=h.harvest_date,
        latitude=h.latitude,
        longitude=h.longitude,
        photos=photos,
        notes=h.notes,
        idempotency_key=h.idempotency_key,
        status=h.status,
        device_timestamp=h.device_timestamp,
        server_timestamp=h.server_timestamp,
        quality_grade=h.quality_grade,
        verification_remarks=h.verification_remarks,
        verified_by_user_id=h.verified_by_user_id,
        verified_at=h.verified_at,
        allocated_quantity=h.allocated_quantity,
        available_quantity=available_qty,
        batch_id=batch_code,
        public_trace_token=trace_token,
        public_trace_url=trace_url,
        qr_status=qr_status,
    )

@router.post("/", response_model=HarvestOut)
def record_harvest(
    item: HarvestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != UserRole.FARMER or not current_user.farmer_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only registered farmers can record harvests"
        )
    farmer = current_user.farmer_profile

    # Idempotency check: don't duplicate if retried
    existing = db.query(Harvest).filter(Harvest.idempotency_key == item.idempotency_key).first()
    if existing:
        return harvest_to_out(existing)

    farm = db.query(Farm).filter(Farm.id == item.farm_id, Farm.farmer_id == farmer.id).first()
    if not farm:
        raise HTTPException(status_code=400, detail="Associated farm not found or not owned by farmer")

    harvest_id_str = generate_harvest_id(db)
    
    harvest = Harvest(
        harvest_id=harvest_id_str,
        idempotency_key=item.idempotency_key,
        farmer_id=farmer.id,
        farm_id=item.farm_id,
        crop_name=item.crop_name,
        variety=item.variety,
        quantity=item.quantity,
        measurement_unit=item.measurement_unit,
        harvest_date=item.harvest_date,
        latitude=item.latitude,
        longitude=item.longitude,
        photos_json=json.dumps(item.photos),
        notes=item.notes,
        status=HarvestStatus.SUBMITTED,
        device_timestamp=item.device_timestamp,
        server_timestamp=datetime.utcnow(),
        allocated_quantity=0.0
    )
    db.add(harvest)
    db.commit()
    db.refresh(harvest)
    return harvest_to_out(harvest)

@router.post("/sync", response_model=HarvestSyncResponse)
def sync_offline_harvests(
    sync_req: HarvestSyncRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Offline sync endpoint used by Android WorkManager.
    Accepts a batch of offline recorded harvests, validates idempotency,
    and returns acknowledged keys.
    """
    if current_user.role != UserRole.FARMER or not current_user.farmer_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only registered farmers can synchronize harvests"
        )
    farmer = current_user.farmer_profile
    
    acknowledged_keys = []
    errors = []
    synced_count = 0
    failed_count = 0

    for item in sync_req.items:
        try:
            # Check idempotency
            existing = db.query(Harvest).filter(Harvest.idempotency_key == item.idempotency_key).first()
            if existing:
                acknowledged_keys.append(item.idempotency_key)
                synced_count += 1
                continue

            # Verify farm
            farm = db.query(Farm).filter(Farm.id == item.farm_id, Farm.farmer_id == farmer.id).first()
            if not farm:
                # If farm not found by exact ID, fallback to first farm of farmer or error
                farm = db.query(Farm).filter(Farm.farmer_id == farmer.id).first()
                if not farm:
                    failed_count += 1
                    errors.append({
                        "key": item.idempotency_key,
                        "error": "No valid farm found for this farmer"
                    })
                    continue

            harvest_id_str = generate_harvest_id(db)
            harvest = Harvest(
                harvest_id=harvest_id_str,
                idempotency_key=item.idempotency_key,
                farmer_id=farmer.id,
                farm_id=farm.id,
                crop_name=item.crop_name,
                variety=item.variety,
                quantity=item.quantity,
                measurement_unit=item.measurement_unit,
                harvest_date=item.harvest_date,
                latitude=item.latitude,
                longitude=item.longitude,
                photos_json=json.dumps(item.photos),
                notes=item.notes,
                status=HarvestStatus.SUBMITTED,
                device_timestamp=item.device_timestamp,
                server_timestamp=datetime.utcnow(),
                allocated_quantity=0.0
            )
            db.add(harvest)
            db.flush()
            acknowledged_keys.append(item.idempotency_key)
            synced_count += 1
        except Exception as e:
            failed_count += 1
            errors.append({"key": item.idempotency_key, "error": str(e)})

    db.commit()
    return HarvestSyncResponse(
        synced_count=synced_count,
        failed_count=failed_count,
        acknowledged_keys=acknowledged_keys,
        errors=errors
    )

@router.get("/", response_model=List[HarvestOut])
def list_harvests(
    status_filter: Optional[str] = Query(None, alias="status"),
    crop_filter: Optional[str] = Query(None, alias="crop"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Harvest)
    
    if current_user.role == UserRole.FARMER:
        if not current_user.farmer_profile:
            return []
        query = query.filter(Harvest.farmer_id == current_user.farmer_profile.id)
    elif current_user.role == UserRole.FPO_ADMIN:
        # Organization isolation
        query = query.join(Farmer).filter(Farmer.fpo_id == current_user.organization_id)
        
    if status_filter:
        query = query.filter(Harvest.status == status_filter)
    if crop_filter:
        query = query.filter(Harvest.crop_name.ilike(f"%{crop_filter}%"))
        
    harvests = query.order_by(Harvest.server_timestamp.desc()).all()
    return [harvest_to_out(h) for h in harvests]

@router.get("/{harvest_id}", response_model=HarvestOut)
def get_harvest(
    harvest_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    harvest = db.query(Harvest).filter(Harvest.id == harvest_id).first()
    if not harvest:
        raise HTTPException(status_code=404, detail="Harvest record not found")
        
    if current_user.role == UserRole.FARMER and harvest.farmer_id != current_user.farmer_profile.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    return harvest_to_out(harvest)

@router.post("/{harvest_id}/verify", response_model=HarvestOut)
def verify_harvest(
    harvest_id: int,
    body: HarvestVerifyRequest,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    harvest = db.query(Harvest).filter(Harvest.id == harvest_id).first()
    if not harvest:
        raise HTTPException(status_code=404, detail="Harvest not found")
        
    if body.approved:
        harvest.status = HarvestStatus.VERIFIED
        harvest.quality_grade = body.quality_grade or "Grade A"
    else:
        harvest.status = HarvestStatus.REJECTED
        
    harvest.verification_remarks = body.verification_remarks
    harvest.verified_by_user_id = current_user.id
    harvest.verified_at = datetime.utcnow()
    
    # Audit trail
    audit = AuditLog(
        user_id=current_user.id,
        action="HARVEST_VERIFIED" if body.approved else "HARVEST_REJECTED",
        entity_type="Harvest",
        entity_id=harvest.harvest_id,
        details_json=json.dumps({
            "grade": harvest.quality_grade,
            "remarks": harvest.verification_remarks
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(harvest)
    return harvest_to_out(harvest)
