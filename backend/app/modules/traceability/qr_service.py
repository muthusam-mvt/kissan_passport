import io
import json
import os
import secrets
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

import qrcode
from fastapi import HTTPException, Request
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.audit import AuditLog
from app.models.batch import Batch
from app.models.qr_code import QRCodeRecord, QRStatus


def _is_localhost_url(url: str) -> bool:
    try:
        parsed = urlparse(url if "://" in url else f"https://{url}")
        host = (parsed.hostname or "").lower()
        return host in ("localhost", "127.0.0.1", "0.0.0.0", "::1")
    except Exception:
        return True


def _normalize_base_url(raw: str) -> str:
    val = raw.strip().rstrip("/")
    if not val:
        return ""
    if "://" not in val:
        scheme = "http" if _is_localhost_url(val) else "https"
        val = f"{scheme}://{val}"
    return val.rstrip("/")


def resolve_public_base_url(request: Optional[Request] = None) -> str:
    """
    Resolves the configured public application domain for QR traceability URLs.
    In production, localhost/development URLs are strictly rejected.
    """
    env_public = os.getenv("PUBLIC_BASE_URL", "").strip()
    env_domain = os.getenv("APP_DOMAIN", "").strip()
    is_prod = settings.ENVIRONMENT.strip().lower() == "production"

    explicit = env_public or env_domain
    if explicit:
        normalized = _normalize_base_url(explicit)
        if is_prod and _is_localhost_url(normalized):
            raise HTTPException(
                status_code=500,
                detail="Production QR generation requires a non-localhost PUBLIC_BASE_URL or APP_DOMAIN."
            )
        return normalized

    # Check settings values (e.g. loaded from .env file)
    cfg_url = (settings.APP_DOMAIN or settings.PUBLIC_BASE_URL or "").strip()
    if cfg_url:
        normalized = _normalize_base_url(cfg_url)
        if not _is_localhost_url(normalized):
            return normalized
        render_external = os.getenv("RENDER_EXTERNAL_URL", "").strip()
        if is_prod and render_external and not _is_localhost_url(render_external):
            return _normalize_base_url(render_external)
        if is_prod:
            raise HTTPException(
                status_code=500,
                detail="Production QR generation requires PUBLIC_BASE_URL or APP_DOMAIN to be set to your public domain."
            )

    # Non-production fallback: if request originates from a non-localhost domain/LAN IP, use it
    if request is not None:
        fwd_host = request.headers.get("x-forwarded-host", "").split(",")[0].strip()
        fwd_proto = request.headers.get("x-forwarded-proto", "https").split(",")[0].strip()
        if fwd_host and not _is_localhost_url(fwd_host):
            return f"{fwd_proto}://{fwd_host}".rstrip("/")

        origin = request.headers.get("origin", "").strip()
        if origin and not _is_localhost_url(origin):
            return _normalize_base_url(origin)

    return _normalize_base_url(settings.PUBLIC_BASE_URL or "http://localhost:3000")


def build_trace_url(token: str, request: Optional[Request] = None) -> str:
    base = resolve_public_base_url(request)
    return f"{base}/trace/{token}"


def generate_secure_token() -> str:
    return secrets.token_urlsafe(18)


def generate_qr_code_id(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(QRCodeRecord).count() + 1
    candidate = f"KP-QR-{year}-{count:04d}"
    while db.query(QRCodeRecord).filter(QRCodeRecord.qr_code_id == candidate).first():
        count += 1
        candidate = f"KP-QR-{year}-{count:04d}"
    return candidate


def _make_qr_object(data: str, box_size: int = 10, border: int = 4) -> qrcode.QRCode:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    return qr


def generate_qr_svg(url: str) -> str:
    """Generates a crisp, real, scannable vector SVG QR code encoding `url`."""
    qr = _make_qr_object(url, box_size=10, border=4)
    matrix = qr.get_matrix()
    modules = len(matrix)
    box = 10
    size = modules * box

    path_cmds = []
    for r, row in enumerate(matrix):
        y = r * box
        for c, cell in enumerate(row):
            if cell:
                x = c * box
                path_cmds.append(f"M{x},{y}h{box}v{box}h-{box}z")

    path_data = "".join(path_cmds)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges" role="img" '
        f'aria-label="Kisan Passport Traceability QR Code">\n'
        f'  <rect width="{size}" height="{size}" fill="#ffffff"/>\n'
        f'  <path d="{path_data}" fill="#0f172a"/>\n'
        f'</svg>'
    )


def generate_qr_png(
    url: str,
    labeled: bool = False,
    batch_id: Optional[str] = None,
    crop_name: Optional[str] = None,
    quality_grade: Optional[str] = None,
    fpo_name: Optional[str] = None,
) -> bytes:
    """Generates a high-contrast, scannable PNG QR code (optionally with a printable label footer)."""
    qr = _make_qr_object(url, box_size=12, border=4)
    qr_img = qr.make_image(fill_color="#0f172a", back_color="#ffffff").convert("RGB")

    if not labeled:
        buf = io.BytesIO()
        qr_img.save(buf, format="PNG")
        return buf.getvalue()

    qr_w, qr_h = qr_img.size
    header_h = 56
    footer_h = 108
    canvas_w = max(qr_w + 48, 460)
    canvas_h = header_h + qr_h + footer_h

    canvas = Image.new("RGB", (canvas_w, canvas_h), "#ffffff")
    draw = ImageDraw.Draw(canvas)

    # Outer border
    draw.rectangle([4, 4, canvas_w - 5, canvas_h - 5], outline="#065f46", width=3)
    # Header bar
    draw.rectangle([4, 4, canvas_w - 5, header_h], fill="#064e3b")

    font_default = ImageFont.load_default()
    title_text = "KISAN PASSPORT • VERIFIED PRODUCE"
    draw.text((20, 22), title_text, fill="#ffffff", font=font_default)

    qr_x = (canvas_w - qr_w) // 2
    canvas.paste(qr_img, (qr_x, header_h + 6))

    y_cursor = header_h + qr_h + 14
    line1 = f"Batch: {batch_id or 'N/A'}  |  {crop_name or 'Produce'}"
    line2 = f"Grade: {quality_grade or 'Verified'}  |  FPO: {(fpo_name or 'Kisan FPO')[:28]}"
    line3 = "Scan with phone camera to verify origin & quality"
    draw.text((20, y_cursor), line1, fill="#0f172a", font=font_default)
    draw.text((20, y_cursor + 22), line2, fill="#065f46", font=font_default)
    draw.text((20, y_cursor + 46), line3, fill="#475569", font=font_default)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    return buf.getvalue()


def _persist_qr_files(token: str, target_url: str) -> tuple[str, str]:
    qr_dir = os.path.join(settings.UPLOAD_DIR, "qr_codes")
    os.makedirs(qr_dir, exist_ok=True)

    png_rel = f"/uploads/qr_codes/{token}.png"
    svg_rel = f"/uploads/qr_codes/{token}.svg"
    png_abs = os.path.join(qr_dir, f"{token}.png")
    svg_abs = os.path.join(qr_dir, f"{token}.svg")

    with open(png_abs, "wb") as f:
        f.write(generate_qr_png(target_url))
    with open(svg_abs, "w", encoding="utf-8") as f:
        f.write(generate_qr_svg(target_url))

    return png_rel, svg_rel


def ensure_qr_for_batch(
    db: Session,
    batch: Batch,
    created_by_user_id: Optional[int] = None,
    request: Optional[Request] = None,
    allow_reactivate_none: bool = True,
) -> QRCodeRecord:
    """
    Ensures an active QRCodeRecord exists for `batch` without creating duplicates.
    If an ACTIVE record already exists, returns it (and ensures image files exist).
    """
    existing_active = (
        db.query(QRCodeRecord)
        .filter(QRCodeRecord.batch_id == batch.id, QRCodeRecord.status == QRStatus.ACTIVE)
        .order_by(QRCodeRecord.id.desc())
        .first()
    )
    if existing_active:
        target_url = build_trace_url(existing_active.token, request)
        png_abs = os.path.join(settings.UPLOAD_DIR, "qr_codes", f"{existing_active.token}.png")
        if existing_active.target_url != target_url or not os.path.exists(png_abs):
            png_rel, svg_rel = _persist_qr_files(existing_active.token, target_url)
            existing_active.target_url = target_url
            existing_active.image_path = png_rel
            existing_active.svg_path = svg_rel
            batch.qr_code_image_path = png_rel
            db.commit()
            db.refresh(existing_active)
        return existing_active

    # Check if batch already had a QR that was deliberately revoked/disabled
    latest_existing = (
        db.query(QRCodeRecord)
        .filter(QRCodeRecord.batch_id == batch.id)
        .order_by(QRCodeRecord.id.desc())
        .first()
    )
    if latest_existing and not allow_reactivate_none:
        return latest_existing

    # Check if batch's public_trace_token is unused in qr_codes
    token = batch.public_trace_token
    if not token or db.query(QRCodeRecord).filter(QRCodeRecord.token == token).first():
        token = generate_secure_token()
        batch.public_trace_token = token

    target_url = build_trace_url(token, request)
    png_rel, svg_rel = _persist_qr_files(token, target_url)

    qr_record = QRCodeRecord(
        qr_code_id=generate_qr_code_id(db),
        batch_id=batch.id,
        token=token,
        target_url=target_url,
        image_path=png_rel,
        svg_path=svg_rel,
        status=QRStatus.ACTIVE,
        version=(latest_existing.version + 1) if latest_existing else 1,
        regenerated_from_id=latest_existing.id if latest_existing else None,
        reason="Initial QR code generated for certified batch",
        created_by_user_id=created_by_user_id,
    )
    batch.qr_code_image_path = png_rel
    db.add(qr_record)
    db.commit()
    db.refresh(qr_record)
    return qr_record


def regenerate_qr_for_batch(
    db: Session,
    batch: Batch,
    user_id: int,
    reason: str,
    request: Optional[Request] = None,
) -> QRCodeRecord:
    """
    Controlled QR regeneration workflow:
    Revokes any existing active QR code for the batch and issues a brand new token + image.
    """
    clean_reason = (reason or "").strip()
    if not clean_reason:
        raise HTTPException(status_code=400, detail="A reason is required to regenerate a QR code")

    now = datetime.utcnow()
    prev_records = (
        db.query(QRCodeRecord)
        .filter(QRCodeRecord.batch_id == batch.id)
        .order_by(QRCodeRecord.id.desc())
        .all()
    )
    prev_id = prev_records[0].id if prev_records else None
    next_version = (prev_records[0].version + 1) if prev_records else 1

    for rec in prev_records:
        if rec.status == QRStatus.ACTIVE:
            rec.status = QRStatus.REVOKED
            rec.revoked_at = now
            rec.revoked_by_user_id = user_id
            rec.reason = clean_reason

    new_token = generate_secure_token()
    target_url = build_trace_url(new_token, request)
    png_rel, svg_rel = _persist_qr_files(new_token, target_url)

    new_qr = QRCodeRecord(
        qr_code_id=generate_qr_code_id(db),
        batch_id=batch.id,
        token=new_token,
        target_url=target_url,
        image_path=png_rel,
        svg_path=svg_rel,
        status=QRStatus.ACTIVE,
        version=next_version,
        regenerated_from_id=prev_id,
        reason=clean_reason,
        created_by_user_id=user_id,
    )
    batch.public_trace_token = new_token
    batch.qr_code_image_path = png_rel

    db.add(new_qr)
    db.add(
        AuditLog(
            user_id=user_id,
            action="QR_REGENERATED",
            entity_type="Batch",
            entity_id=batch.batch_id,
            details_json=json.dumps({
                "new_qr_code_id": new_qr.qr_code_id,
                "version": next_version,
                "reason": clean_reason,
            }),
        )
    )
    db.commit()
    db.refresh(new_qr)
    return new_qr


def update_qr_status_for_batch(
    db: Session,
    batch: Batch,
    new_status: QRStatus,
    user_id: int,
    reason: Optional[str] = None,
) -> QRCodeRecord:
    """Updates status of the batch's latest QR code (DISABLE / REVOKE / RE-ENABLE)."""
    qr = (
        db.query(QRCodeRecord)
        .filter(QRCodeRecord.batch_id == batch.id)
        .order_by(QRCodeRecord.id.desc())
        .first()
    )
    if not qr:
        raise HTTPException(status_code=404, detail="No QR code record found for this batch")

    if qr.status == QRStatus.REVOKED and new_status == QRStatus.ACTIVE:
        raise HTTPException(
            status_code=400,
            detail="Revoked QR codes cannot be re-activated. Use the controlled regenerate workflow instead."
        )

    qr.status = new_status
    if new_status in (QRStatus.REVOKED, QRStatus.DISABLED):
        qr.revoked_at = datetime.utcnow()
        qr.revoked_by_user_id = user_id
        if reason:
            qr.reason = reason.strip()
    elif new_status == QRStatus.ACTIVE:
        qr.revoked_at = None
        qr.revoked_by_user_id = None
        if reason:
            qr.reason = reason.strip()

    db.add(
        AuditLog(
            user_id=user_id,
            action=f"QR_STATUS_{new_status.value}",
            entity_type="Batch",
            entity_id=batch.batch_id,
            details_json=json.dumps({
                "qr_code_id": qr.qr_code_id,
                "status": new_status.value,
                "reason": reason or "",
            }),
        )
    )
    db.commit()
    db.refresh(qr)
    return qr
