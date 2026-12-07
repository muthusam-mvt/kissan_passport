import json
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, get_optional_current_user
from app.models.user import User, UserRole
from app.models.farm import Farm
from app.models.harvest import Harvest, HarvestStatus
from app.models.audit import AuditLog
from app.modules.ai.service import ai_service
from app.modules.harvests.router import generate_harvest_id, harvest_to_out
from app.schemas.harvest import HarvestOut

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

class AIChatRequest(BaseModel):
    message: str
    language: Optional[str] = "en"
    farm_id: Optional[int] = None
    farm_name: Optional[str] = None

class AIChatResponse(BaseModel):
    type: str  # INFORMATION or HARVEST_DRAFT
    reply: str
    language: str
    draft_harvest: Optional[Dict[str, Any]] = None
    ready_for_confirmation: bool = False
    missing_fields: Optional[List[str]] = []

class AIConfirmHarvestRequest(BaseModel):
    farm_id: int
    crop_name: str
    variety: Optional[str] = "Standard"
    quantity: float
    measurement_unit: Optional[str] = "Quintals"
    harvest_date: Optional[str] = None
    notes: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

@router.post("/chat", response_model=AIChatResponse)
def ai_chat(
    req: AIChatRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Kisan Passport AI Assistant.
    Capability A: Answers questions about the application and workflows.
    Capability B: Conversational harvest entry on behalf of farmers with structured draft preparation.
    """
    farmer_ctx = {}
    if current_user and current_user.role == UserRole.FARMER and current_user.farmer_profile:
        farms = db.query(Farm).filter(Farm.farmer_id == current_user.farmer_profile.id).all()
        if farms:
            f = farms[0]
            farmer_ctx = {
                "farmer_id": current_user.farmer_profile.id,
                "farmer_name": current_user.full_name,
                "farm_id": req.farm_id or f.id,
                "farm_name": req.farm_name or f.farm_name,
                "latitude": f.latitude,
                "longitude": f.longitude
            }

    result = ai_service.query(
        message=req.message,
        language=req.language or "en",
        farmer_context=farmer_ctx
    )
    return AIChatResponse(**result)

@router.post("/confirm-harvest", response_model=HarvestOut)
def ai_confirm_harvest(
    body: AIConfirmHarvestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Confirms an AI-prepared draft harvest record and commits it directly
    to the central database through the standard workflow.
    """
    if current_user.role != UserRole.FARMER or not current_user.farmer_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only registered farmers can confirm harvest entries"
        )
    farmer = current_user.farmer_profile

    # Validate or fallback farm
    farm = db.query(Farm).filter(Farm.id == body.farm_id, Farm.farmer_id == farmer.id).first()
    if not farm:
        farm = db.query(Farm).filter(Farm.farmer_id == farmer.id).first()
        if not farm:
            # Auto-create default farm if farmer doesn't have one yet
            farm = Farm(
                farmer_id=farmer.id,
                farm_name="Main Plot",
                crop_type=body.crop_name,
                area=2.0,
                measurement_unit="Acres",
                village=farmer.village,
                district=farmer.district,
                latitude=body.latitude or 18.1512,
                longitude=body.longitude or 74.5786
            )
            db.add(farm)
            db.flush()

    harvest_id_str = generate_harvest_id(db)
    harvest_date_val = datetime.utcnow()
    if body.harvest_date:
        try:
            harvest_date_val = datetime.fromisoformat(body.harvest_date.replace("Z", "+00:00"))
        except Exception:
            harvest_date_val = datetime.utcnow()

    import uuid
    harvest = Harvest(
        harvest_id=harvest_id_str,
        idempotency_key=f"ai_entry_{uuid.uuid4().hex[:12]}",
        farmer_id=farmer.id,
        farm_id=farm.id,
        crop_name=body.crop_name,
        variety=body.variety,
        quantity=body.quantity,
        measurement_unit=body.measurement_unit or "Quintals",
        harvest_date=harvest_date_val,
        latitude=body.latitude or farm.latitude,
        longitude=body.longitude or farm.longitude,
        photos_json="[]",
        notes=body.notes or "Conversational entry via Kisan Passport AI Assistant",
        status=HarvestStatus.SUBMITTED,
        device_timestamp=datetime.utcnow(),
        server_timestamp=datetime.utcnow(),
        allocated_quantity=0.0
    )
    db.add(harvest)

    audit = AuditLog(
        user_id=current_user.id,
        action="AI_HARVEST_RECORDED",
        entity_type="Harvest",
        entity_id=harvest_id_str,
        details_json=json.dumps({
            "crop": body.crop_name,
            "quantity": body.quantity,
            "channel": "AI_ASSISTANT"
        })
    )
    db.add(audit)
    db.commit()
    db.refresh(harvest)

    return harvest_to_out(harvest)
