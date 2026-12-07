import json
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.audit import AuditLog
from app.models.batch import Batch, BatchHarvestItem, BatchStatus
from app.models.harvest import Harvest, HarvestStatus
from app.models.organization import Organization
from app.models.qr_code import QRCodeRecord, QRStatus
from app.models.user import User, UserRole
from app.modules.traceability.qr_service import (
    build_trace_url,
    ensure_qr_for_batch,
    generate_secure_token,
    regenerate_qr_for_batch,
    update_qr_status_for_batch,
)
from app.schemas.batch import (
    BatchCreate,
    BatchHarvestItemOut,
    BatchHashProof,
    BatchOut,
    QRCodeOut,
    QRRegenerateRequest,
    QRStatusUpdateRequest,
)

router = APIRouter(prefix="/batches", tags=["Batches"])


def generate_batch_id(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(Batch).count() + 1
    candidate = f"KP-BAT-{year}-{count:04d}"
    while db.query(Batch).filter(Batch.batch_id == candidate).first():
        count += 1
        candidate = f"KP-BAT-{year}-{count:04d}"
    return candidate


def compute_batch_merkle_hash(batch: Batch, items: Optional[List[BatchHarvestItem]] = None) -> str:
    return batch.compute_hash(items)


def _qr_to_out(qr: QRCodeRecord, batch: Batch) -> QRCodeOut:
    api_prefix = settings.API_V1_STR
    return QRCodeOut(
        qr_code_id=qr.qr_code_id,
        batch_id=batch.id,
        batch_code=batch.batch_id,
        token=qr.token,
        target_url=qr.target_url,
        svg_url=f"{api_prefix}/trace/{qr.token}/qr-svg",
        png_url=f"{api_prefix}/trace/{qr.token}/qr-png",
        printable_png_url=f"{api_prefix}/trace/{qr.token}/qr-png?labeled=1",
        status=qr.status.value,
        version=qr.version,
        reason=qr.reason,
        scan_count=qr.scan_count,
        last_scanned_at=qr.last_scanned_at,
        revoked_at=qr.revoked_at,
        created_at=qr.created_at,
    )


def batch_to_out(b: Batch, db: Optional[Session] = None, request: Optional[Request] = None) -> BatchOut:
    items = []
    farmer_ids = set()
    for item in b.harvest_items:
        h = item.harvest
        farmer_ids.add(h.farmer_id)
        items.append(BatchHarvestItemOut(
            harvest_id=h.harvest_id,
            farmer_name=h.farmer.full_name,
            village=h.farmer.village,
            district=h.farmer.district,
            allocated_quantity=item.allocated_quantity,
            measurement_unit=h.measurement_unit
        ))

    latest_qr = b.qr_codes[0] if b.qr_codes else None
    if latest_qr is None and db is not None:
        latest_qr = ensure_qr_for_batch(db, b, request=request)

    active_token = latest_qr.token if latest_qr else b.public_trace_token
    trace_url = latest_qr.target_url if latest_qr else build_trace_url(active_token, request)
    api_prefix = settings.API_V1_STR

    return BatchOut(
        id=b.id,
        batch_id=b.batch_id,
        fpo_id=b.fpo_id,
        fpo_name=b.organization.name if b.organization else None,
        crop_name=b.crop_name,
        variety=b.variety,
        total_quantity=b.total_quantity,
        measurement_unit=b.measurement_unit,
        quality_grade=b.quality_grade,
        status=b.status,
        public_trace_token=active_token,
        public_trace_url=trace_url,
        qr_code_id=latest_qr.qr_code_id if latest_qr else None,
        qr_status=latest_qr.status.value if latest_qr else "ACTIVE",
        qr_svg_url=f"{api_prefix}/trace/{active_token}/qr-svg",
        qr_png_url=f"{api_prefix}/trace/{active_token}/qr-png",
        qr_scan_count=latest_qr.scan_count if latest_qr else 0,
        cryptographic_hash=b.cryptographic_hash,
        created_at=b.created_at,
        contributing_farmers_count=len(farmer_ids),
        items=items
    )


def _authorize_batch_management(batch: Batch, current_user: User) -> None:
    if (
        current_user.role == UserRole.FPO_ADMIN
        and current_user.organization_id
        and batch.fpo_id != current_user.organization_id
    ):
        raise HTTPException(status_code=403, detail="Unauthorized to manage QR codes for another FPO's batch")


@router.post("/", response_model=BatchOut)
def create_batch(
    body: BatchCreate,
    request: Request,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    if body.idempotency_key:
        existing_batch = db.query(Batch).filter(Batch.idempotency_key == body.idempotency_key).first()
        if existing_batch:
            ensure_qr_for_batch(db, existing_batch, created_by_user_id=current_user.id, request=request)
            return batch_to_out(existing_batch, db, request)

    fpo_id = current_user.organization_id
    if not fpo_id:
        fpo = db.query(Organization).first()
        if not fpo:
            raise HTTPException(status_code=400, detail="No FPO organization found")
        fpo_id = fpo.id

    if not body.allocations:
        raise HTTPException(status_code=400, detail="At least one verified harvest must be selected")

    total_batch_qty = 0.0
    items_to_create = []

    for alloc in body.allocations:
        harvest = db.query(Harvest).filter(Harvest.id == alloc.harvest_id).first()
        if not harvest:
            raise HTTPException(status_code=404, detail=f"Harvest ID {alloc.harvest_id} not found")

        if harvest.status != HarvestStatus.VERIFIED:
            raise HTTPException(
                status_code=400,
                detail=f"Harvest {harvest.harvest_id} is not verified. Only verified harvests can be batched."
            )

        available_qty = harvest.quantity - harvest.allocated_quantity
        if alloc.quantity <= 0 or alloc.quantity > (available_qty + 1e-6):
            raise HTTPException(
                status_code=400,
                detail=f"Requested {alloc.quantity} {harvest.measurement_unit} exceeds available {available_qty} for {harvest.harvest_id}"
            )

        # Allocate quantity
        harvest.allocated_quantity += alloc.quantity
        total_batch_qty += alloc.quantity
        items_to_create.append((harvest, alloc.quantity))

    batch_id_str = generate_batch_id(db)
    public_token = generate_secure_token()
    now = datetime.utcnow()

    batch = Batch(
        batch_id=batch_id_str,
        fpo_id=fpo_id,
        crop_name=body.crop_name,
        variety=body.variety,
        total_quantity=round(total_batch_qty, 2),
        measurement_unit=body.measurement_unit,
        quality_grade=body.quality_grade,
        public_trace_token=public_token,
        idempotency_key=body.idempotency_key,
        status=BatchStatus.AVAILABLE,
        created_at=now
    )
    db.add(batch)
    db.flush()

    created_items = []
    for harvest, qty in items_to_create:
        item = BatchHarvestItem(
            batch_id=batch.id,
            harvest_id=harvest.id,
            allocated_quantity=qty
        )
        db.add(item)
        created_items.append(item)

    db.flush()
    batch.cryptographic_hash = compute_batch_merkle_hash(batch, created_items)

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="BATCH_CREATED",
        entity_type="Batch",
        entity_id=batch.batch_id,
        details_json=json.dumps({
            "total_quantity": total_batch_qty,
            "items_count": len(items_to_create),
            "cryptographic_hash": batch.cryptographic_hash
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(batch)

    # Generate & persist real scannable QR code record
    ensure_qr_for_batch(db, batch, created_by_user_id=current_user.id, request=request)
    db.refresh(batch)

    return batch_to_out(batch, db, request)


@router.post("/{batch_id}/qr/generate", response_model=QRCodeOut)
def generate_batch_qr(
    batch_id: int,
    request: Request,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Idempotently ensures an active QR code exists for the batch without creating duplicates."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    _authorize_batch_management(batch, current_user)

    qr = ensure_qr_for_batch(
        db,
        batch,
        created_by_user_id=current_user.id,
        request=request,
        allow_reactivate_none=False,
    )
    return _qr_to_out(qr, batch)


@router.post("/{batch_id}/qr/regenerate", response_model=QRCodeOut)
def regenerate_batch_qr(
    batch_id: int,
    body: QRRegenerateRequest,
    request: Request,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Controlled QR regeneration: revokes old QR token and issues a new scannable token."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    _authorize_batch_management(batch, current_user)

    new_qr = regenerate_qr_for_batch(
        db,
        batch=batch,
        user_id=current_user.id,
        reason=body.reason,
        request=request,
    )
    return _qr_to_out(new_qr, batch)


@router.put("/{batch_id}/qr/status", response_model=QRCodeOut)
def update_batch_qr_status(
    batch_id: int,
    body: QRStatusUpdateRequest,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Enables, disables, or revokes a batch's current QR code."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    _authorize_batch_management(batch, current_user)

    try:
        target_status = QRStatus(body.status.upper())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid QR status. Must be ACTIVE, DISABLED, or REVOKED.")

    qr = update_qr_status_for_batch(db, batch, target_status, current_user.id, body.reason)
    return _qr_to_out(qr, batch)


@router.get("/{batch_id}/qr/history", response_model=List[QRCodeOut])
def get_batch_qr_history(
    batch_id: int,
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    _authorize_batch_management(batch, current_user)

    records = (
        db.query(QRCodeRecord)
        .filter(QRCodeRecord.batch_id == batch.id)
        .order_by(QRCodeRecord.id.desc())
        .all()
    )
    return [_qr_to_out(r, batch) for r in records]


@router.get("/{batch_id}/hash-proof", response_model=BatchHashProof)
def get_batch_hash_proof(
    batch_id: int,
    db: Session = Depends(get_db)
):
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    items_repr = [
        f"Harvest {item.harvest.harvest_id} ({item.harvest.farmer.full_name}): {item.allocated_quantity} {item.harvest.measurement_unit}"
        for item in batch.harvest_items
    ]

    expected_hash = compute_batch_merkle_hash(batch, batch.harvest_items)
    is_valid = (batch.cryptographic_hash == expected_hash) if batch.cryptographic_hash else False

    return BatchHashProof(
        batch_id=batch.batch_id,
        cryptographic_hash=batch.cryptographic_hash or expected_hash,
        algorithm="SHA-256",
        merkle_components=items_repr,
        anchored_at=batch.created_at,
        is_valid=is_valid
    )


@router.get("/", response_model=List[BatchOut])
def list_batches(
    request: Request,
    status_filter: Optional[str] = None,
    crop_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Batch)

    if current_user.role == UserRole.FPO_ADMIN and current_user.organization_id:
        query = query.filter(Batch.fpo_id == current_user.organization_id)

    if status_filter:
        query = query.filter(Batch.status == status_filter)
    if crop_filter:
        query = query.filter(Batch.crop_name.ilike(f"%{crop_filter}%"))

    batches = query.order_by(Batch.created_at.desc()).all()
    return [batch_to_out(b, db, request) for b in batches]


@router.get("/{batch_id}", response_model=BatchOut)
def get_batch(
    batch_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    if current_user.role == UserRole.FPO_ADMIN and current_user.organization_id and batch.fpo_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    return batch_to_out(batch, db, request)
