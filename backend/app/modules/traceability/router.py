from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.batch import Batch
from app.models.consent import Consent, ConsentStatus, DataCategory
from app.models.harvest import HarvestStatus
from app.models.order import PurchaseOrder
from app.models.qr_code import QRCodeRecord, QRStatus
from app.modules.traceability.qr_service import (
    build_trace_url,
    ensure_qr_for_batch,
    generate_qr_png,
    generate_qr_svg,
)
from app.schemas.trace import (
    PublicBatchTraceResponse,
    TraceOriginFarmer,
    TraceTimelineEvent,
)

router = APIRouter(prefix="/trace", tags=["Traceability (Public)"])

CROP_CATEGORY_MAP = {
    "soybean": "Oilseeds & Legumes",
    "soya": "Oilseeds & Legumes",
    "groundnut": "Oilseeds & Legumes",
    "sunflower": "Oilseeds & Legumes",
    "mustard": "Oilseeds & Legumes",
    "wheat": "Cereals & Grains",
    "rice": "Cereals & Grains",
    "paddy": "Cereals & Grains",
    "maize": "Cereals & Grains",
    "jowar": "Cereals & Millets",
    "bajra": "Cereals & Millets",
    "gram": "Pulses",
    "chana": "Pulses",
    "tur": "Pulses",
    "moong": "Pulses",
    "urad": "Pulses",
    "cotton": "Fiber Crops",
    "sugarcane": "Cash Crops",
    "onion": "Horticulture & Vegetables",
    "tomato": "Horticulture & Vegetables",
    "potato": "Horticulture & Vegetables",
    "turmeric": "Spices & Condiments",
    "chilli": "Spices & Condiments",
}


def infer_product_category(crop_name: str) -> str:
    if not crop_name:
        return "Agricultural Produce"
    key = crop_name.strip().lower()
    for term, category in CROP_CATEGORY_MAP.items():
        if term in key:
            return category
    return "Agricultural Produce"


def anonymize_name(full_name: str) -> str:
    """Anonymize farmer name for public privacy protection (e.g., 'Ramesh Pawar' -> 'Ramesh P.')."""
    if not full_name:
        return "Verified Farmer"
    parts = full_name.strip().split()
    if len(parts) > 1:
        return f"{parts[0]} {parts[-1][0]}."
    return full_name


def _resolve_qr_and_batch(public_token: str, db: Session, request: Optional[Request] = None):
    qr = db.query(QRCodeRecord).filter(QRCodeRecord.token == public_token).first()
    if qr:
        batch = db.query(Batch).filter(Batch.id == qr.batch_id).first()
        if not batch:
            return qr, None
        return qr, batch

    # Fallback for legacy seeded batches that have not yet created a QRCodeRecord row
    batch = db.query(Batch).filter(Batch.public_trace_token == public_token).first()
    if not batch:
        return None, None

    qr = ensure_qr_for_batch(db, batch, request=request)
    return qr, batch


def _get_farmer_consent_flags(db: Session, farmer_id: int) -> dict:
    consents = db.query(Consent).filter(Consent.farmer_id == farmer_id).all()
    revoked_harvest = any(
        c.status == ConsentStatus.REVOKED
        and (c.data_category == DataCategory.HARVEST_RECORDS or c.recipient_role.upper() in ("CONSUMER", "PUBLIC"))
        for c in consents
    )
    revoked_location = any(
        c.status == ConsentStatus.REVOKED and c.data_category == DataCategory.FARM_LOCATION
        for c in consents
    )
    revoked_quality = any(
        c.status == ConsentStatus.REVOKED and c.data_category == DataCategory.QUALITY_REPORTS
        for c in consents
    )
    return {
        "allow_producer_name": not revoked_harvest,
        "allow_village": not revoked_location,
        "allow_quality": not revoked_quality,
    }


@router.get("/{public_token}", response_model=PublicBatchTraceResponse)
def get_public_batch_trace(public_token: str, request: Request, db: Session = Depends(get_db)):
    qr, batch = _resolve_qr_and_batch(public_token, db, request)
    if not qr and not batch:
        raise HTTPException(
            status_code=404,
            detail="Batch traceability record not found or invalid QR token"
        )

    if batch is None:
        raise HTTPException(
            status_code=404,
            detail="Underlying batch record is unavailable or has been removed"
        )

    if qr and qr.status in (QRStatus.REVOKED, QRStatus.DISABLED):
        return JSONResponse(
            status_code=410,
            content={
                "detail": f"This QR code has been {qr.status.value.lower()} and is no longer active.",
                "error_code": f"QR_{qr.status.value}",
                "qr_status": qr.status.value,
                "qr_code_id": qr.qr_code_id,
                "batch_id": batch.batch_id,
                "revoked_at": qr.revoked_at.isoformat() if qr.revoked_at else None,
                "revoked_reason": qr.reason,
                "active_token_replaced": batch.public_trace_token != qr.token,
            }
        )

    # Record public scan telemetry
    if qr:
        qr.scan_count = (qr.scan_count or 0) + 1
        qr.last_scanned_at = datetime.utcnow()
        db.commit()
        db.refresh(qr)

    origins: List[TraceOriginFarmer] = []
    seen_origin_keys = set()
    earliest_harvest = None
    latest_harvest = None
    harvest_dates_set = []
    unverified_count = 0
    verified_remarks_list = []

    for item in batch.harvest_items:
        h = item.harvest
        if not h:
            continue

        if not earliest_harvest or h.harvest_date < earliest_harvest:
            earliest_harvest = h.harvest_date
        if not latest_harvest or h.harvest_date > latest_harvest:
            latest_harvest = h.harvest_date

        iso_day = h.harvest_date.strftime("%Y-%m-%d")
        if iso_day not in harvest_dates_set:
            harvest_dates_set.append(iso_day)

        h_verified = (h.status == HarvestStatus.VERIFIED)
        if not h_verified:
            unverified_count += 1

        consent_flags = _get_farmer_consent_flags(db, h.farmer_id)
        if consent_flags["allow_quality"] and h.verification_remarks:
            if h.verification_remarks not in verified_remarks_list:
                verified_remarks_list.append(h.verification_remarks)

        display_name = (
            anonymize_name(h.farmer.full_name)
            if consent_flags["allow_producer_name"]
            else "Producer Name Withheld (Consent)"
        )
        village_display = h.farmer.village if consent_flags["allow_village"] else None
        grade_display = (
            (h.quality_grade if h_verified else "Pending Verification")
            if consent_flags["allow_quality"]
            else "Withheld (Consent)"
        )

        origin_key = (h.farmer_id, h.crop_name, iso_day)
        if origin_key not in seen_origin_keys:
            seen_origin_keys.add(origin_key)
            origins.append(TraceOriginFarmer(
                farmer_display_name=display_name,
                village=village_display,
                district=h.farmer.district,
                state=h.farmer.state,
                crop=h.crop_name,
                variety=h.variety,
                harvest_date=iso_day,
                harvest_month_year=h.harvest_date.strftime("%B %Y"),
                quality_grade=grade_display,
                is_verified=h_verified,
                consent_status="GRANTED" if consent_flags["allow_producer_name"] else "WITHHELD"
            ))

    if earliest_harvest and latest_harvest:
        if earliest_harvest.month == latest_harvest.month and earliest_harvest.year == latest_harvest.year:
            harvest_period = earliest_harvest.strftime("%B %Y")
        else:
            harvest_period = f"{earliest_harvest.strftime('%b %Y')} – {latest_harvest.strftime('%b %Y')}"
    else:
        harvest_period = "Unavailable"

    fpo_name = batch.organization.name if batch.organization else "Unavailable"
    fpo_code = batch.organization.code if batch.organization else None
    origin_region = (
        f"{batch.organization.district}, {batch.organization.state}"
        if batch.organization else "Unavailable"
    )

    all_harvests_verified = len(batch.harvest_items) > 0 and unverified_count == 0
    expected_hash = batch.compute_hash()
    is_hash_verified = bool(batch.cryptographic_hash and batch.cryptographic_hash == expected_hash)

    if all_harvests_verified and is_hash_verified:
        verification_status = "VERIFIED"
        verification_badge = "FPO Quality Verified & Cryptographically Anchored"
    elif len(batch.harvest_items) > 0 and unverified_count < len(batch.harvest_items):
        verification_status = "PARTIALLY_VERIFIED"
        verification_badge = "Partially Verified Batch"
    else:
        verification_status = "UNVERIFIED"
        verification_badge = "Unverified / Verification Pending"

    timeline: List[TraceTimelineEvent] = []

    if batch.harvest_items:
        timeline.append(TraceTimelineEvent(
            stage="HARVEST_RECORDED",
            title="Field Harvests Recorded",
            description=f"{len(batch.harvest_items)} harvest record(s) registered across {len(origins)} producer plot(s) in {origin_region}.",
            timestamp=earliest_harvest or batch.created_at,
            location=origin_region,
            verified=True,
        ))

    if all_harvests_verified:
        timeline.append(TraceTimelineEvent(
            stage="FPO_VERIFIED",
            title="FPO Quality Inspection & Verification",
            description=f"Physical sample inspection and quality grading ({batch.quality_grade}) verified by {fpo_name}.",
            timestamp=batch.created_at,
            location=fpo_name,
            verified=True,
        ))
    else:
        timeline.append(TraceTimelineEvent(
            stage="VERIFICATION_PENDING",
            title="Quality Verification Incomplete",
            description="One or more contributing harvests have not yet completed FPO verification.",
            timestamp=batch.created_at,
            location=fpo_name,
            verified=False,
        ))

    timeline.append(TraceTimelineEvent(
        stage="BATCH_AGGREGATED",
        title="Batch Aggregation & Cryptographic Anchor",
        description=(
            f"Aggregated into batch {batch.batch_id} totaling {batch.total_quantity} {batch.measurement_unit}. "
            + ("SHA-256 provenance proof verified." if is_hash_verified else "Cryptographic proof unverified or unavailable.")
        ),
        timestamp=batch.created_at,
        location=fpo_name,
        verified=is_hash_verified,
    ))

    orders = (
        db.query(PurchaseOrder)
        .filter(PurchaseOrder.batch_id == batch.id)
        .order_by(PurchaseOrder.order_date.asc())
        .all()
    )
    for po in orders:
        timeline.append(TraceTimelineEvent(
            stage="ORDER_PLACED",
            title="Institutional Purchase Order Placed",
            description=f"Purchase order {po.order_id} placed for {po.requested_quantity} {batch.measurement_unit} (status: {po.delivery_status.value}).",
            timestamp=po.order_date,
            location=fpo_name,
            verified=True,
        ))
        if po.dispatched_date:
            carrier_info = f" via {po.carrier_name}" if po.carrier_name else ""
            vehicle_info = f" ({po.vehicle_number})" if po.vehicle_number else ""
            timeline.append(TraceTimelineEvent(
                stage="DISPATCHED",
                title="Consignment Dispatched",
                description=f"Batch dispatched under PO {po.order_id}{carrier_info}{vehicle_info}. Waybill: {po.waybill_number or 'Recorded'}.",
                timestamp=po.dispatched_date,
                location=fpo_name,
                verified=True,
            ))
        if po.delivered_date or po.accepted_date:
            timeline.append(TraceTimelineEvent(
                stage="DELIVERED",
                title="Delivered & Verified by Buyer",
                description=f"Delivery confirmed ({po.delivery_status.value}). Remarks: {po.acceptance_remarks or 'Intake check completed.'}",
                timestamp=po.accepted_date or po.delivered_date,
                location="Buyer Intake Facility",
                verified=True,
            ))

    active_token = qr.token if qr else batch.public_trace_token
    trace_url = qr.target_url if qr else build_trace_url(active_token, request)

    return PublicBatchTraceResponse(
        batch_id=batch.batch_id,
        public_token=active_token,
        public_trace_url=trace_url,
        crop_name=batch.crop_name,
        variety=batch.variety,
        product_category=infer_product_category(batch.crop_name),
        quality_grade=batch.quality_grade if all_harvests_verified else None,
        verification_status=verification_status,
        is_verified=all_harvests_verified,
        verification_remarks="; ".join(verified_remarks_list) if verified_remarks_list else None,
        total_quantity=batch.total_quantity,
        measurement_unit=batch.measurement_unit,
        fpo_name=fpo_name,
        fpo_code=fpo_code,
        origin_region=origin_region,
        harvest_period=harvest_period,
        harvest_dates=sorted(harvest_dates_set),
        created_at=batch.created_at,
        updated_at=batch.updated_at,
        status=batch.status.value,
        contributing_farms_count=len(batch.harvest_items),
        origins=origins,
        timeline=timeline,
        verification_badge=verification_badge,
        cryptographic_hash=batch.cryptographic_hash,
        hash_algorithm="SHA-256",
        is_hash_verified=is_hash_verified,
        qr_code_id=qr.qr_code_id if qr else None,
        qr_status=qr.status.value if qr else "ACTIVE",
        qr_issued_at=qr.created_at if qr else batch.created_at,
        scan_count=qr.scan_count if qr else 0,
        is_traceable=True,
    )


@router.get("/{public_token}/qr-svg")
def get_batch_qr_svg(
    public_token: str,
    request: Request,
    download: bool = Query(False),
    db: Session = Depends(get_db),
):
    """Generates a real, scannable vector SVG QR code encoding the public traceability URL."""
    qr, batch = _resolve_qr_and_batch(public_token, db, request)
    if not qr and not batch:
        raise HTTPException(status_code=404, detail="QR traceability token not found")
    if batch is None:
        raise HTTPException(status_code=404, detail="Associated batch record unavailable")
    if qr and qr.status in (QRStatus.REVOKED, QRStatus.DISABLED):
        raise HTTPException(status_code=410, detail=f"QR code is {qr.status.value.lower()} and cannot be used")

    trace_url = build_trace_url(qr.token if qr else public_token, request)
    svg = generate_qr_svg(trace_url)
    headers = {"Cache-Control": "no-store"}
    if download:
        headers["Content-Disposition"] = f'attachment; filename="kisan-passport-{batch.batch_id}.svg"'
    return Response(content=svg, media_type="image/svg+xml", headers=headers)


@router.get("/{public_token}/qr-png")
def get_batch_qr_png(
    public_token: str,
    request: Request,
    download: bool = Query(False),
    labeled: bool = Query(False),
    db: Session = Depends(get_db),
):
    """Generates a real, scannable PNG QR code (optionally with printable label details)."""
    qr, batch = _resolve_qr_and_batch(public_token, db, request)
    if not qr and not batch:
        raise HTTPException(status_code=404, detail="QR traceability token not found")
    if batch is None:
        raise HTTPException(status_code=404, detail="Associated batch record unavailable")
    if qr and qr.status in (QRStatus.REVOKED, QRStatus.DISABLED):
        raise HTTPException(status_code=410, detail=f"QR code is {qr.status.value.lower()} and cannot be used")

    trace_url = build_trace_url(qr.token if qr else public_token, request)
    png_bytes = generate_qr_png(
        trace_url,
        labeled=labeled,
        batch_id=batch.batch_id,
        crop_name=f"{batch.crop_name}{f' ({batch.variety})' if batch.variety else ''}",
        quality_grade=batch.quality_grade,
        fpo_name=batch.organization.name if batch.organization else None,
    )
    headers = {"Cache-Control": "no-store"}
    if download:
        suffix = "-label" if labeled else ""
        headers["Content-Disposition"] = f'attachment; filename="kisan-passport-{batch.batch_id}{suffix}.png"'
    return Response(content=png_bytes, media_type="image/png", headers=headers)
