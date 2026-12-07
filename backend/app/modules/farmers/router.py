from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User, UserRole
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.harvest import Harvest, HarvestStatus
from app.models.payment import Payment, PaymentStatus, BeneficiaryType
from app.schemas.farmer import FarmerOut, FarmerDashboardStats, FarmerCreate, FarmerUpdate

router = APIRouter(prefix="/farmers", tags=["Farmers"])

@router.get("/me", response_model=FarmerOut)
def get_my_farmer_profile(
    current_user: User = Depends(require_roles([UserRole.FARMER])),
    db: Session = Depends(get_db)
):
    farmer = current_user.farmer_profile
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    return FarmerOut(
        id=farmer.id,
        farmer_id=farmer.farmer_id,
        user_id=farmer.user_id,
        full_name=farmer.full_name,
        phone_number=farmer.phone_number,
        village=farmer.village,
        district=farmer.district,
        state=farmer.state,
        preferred_language=farmer.preferred_language,
        fpo_id=farmer.fpo_id,
        organization_name=farmer.organization.name if farmer.organization else None,
        registration_date=farmer.registration_date
    )

@router.put("/me", response_model=FarmerOut)
def update_my_farmer_profile(
    body: FarmerUpdate,
    current_user: User = Depends(require_roles([UserRole.FARMER])),
    db: Session = Depends(get_db)
):
    farmer = current_user.farmer_profile
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    
    if body.full_name is not None:
        farmer.full_name = body.full_name
        current_user.full_name = body.full_name
    if body.village is not None:
        farmer.village = body.village
    if body.district is not None:
        farmer.district = body.district
    if body.state is not None:
        farmer.state = body.state
    if body.preferred_language is not None:
        farmer.preferred_language = body.preferred_language

    db.commit()
    db.refresh(farmer)
    return FarmerOut(
        id=farmer.id,
        farmer_id=farmer.farmer_id,
        user_id=farmer.user_id,
        full_name=farmer.full_name,
        phone_number=farmer.phone_number,
        village=farmer.village,
        district=farmer.district,
        state=farmer.state,
        preferred_language=farmer.preferred_language,
        fpo_id=farmer.fpo_id,
        organization_name=farmer.organization.name if farmer.organization else None,
        registration_date=farmer.registration_date
    )

@router.get("/dashboard", response_model=FarmerDashboardStats)
def get_farmer_dashboard(
    current_user: User = Depends(require_roles([UserRole.FARMER])),
    db: Session = Depends(get_db)
):
    farmer = current_user.farmer_profile
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
        
    farms_count = db.query(Farm).filter(Farm.farmer_id == farmer.id).count()
    
    total_harvest_qty = db.query(func.coalesce(func.sum(Harvest.quantity), 0.0)).filter(
        Harvest.farmer_id == farmer.id
    ).scalar()
    
    pending_verif = db.query(Harvest).filter(
        Harvest.farmer_id == farmer.id,
        Harvest.status.in_([HarvestStatus.SUBMITTED, HarvestStatus.UNDER_REVIEW])
    ).count()
    
    verified_count = db.query(Harvest).filter(
        Harvest.farmer_id == farmer.id,
        Harvest.status == HarvestStatus.VERIFIED
    ).count()
    
    recent_payments = db.query(func.coalesce(func.sum(Payment.amount), 0.0)).filter(
        Payment.beneficiary_type == BeneficiaryType.FARMER,
        Payment.beneficiary_id == farmer.id,
        Payment.status == PaymentStatus.SETTLED
    ).scalar()

    return FarmerDashboardStats(
        total_farms=farms_count,
        total_harvest_quantity=float(total_harvest_qty),
        measurement_unit="Quintals",
        pending_verification_count=pending_verif,
        verified_harvest_count=verified_count,
        recent_payments_total=float(recent_payments)
    )

@router.get("/", response_model=List[FarmerOut])
def list_farmers(
    current_user: User = Depends(require_roles([UserRole.FPO_ADMIN, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    query = db.query(Farmer)
    # Organization isolation: FPO only sees its own farmers
    if current_user.role == UserRole.FPO_ADMIN and current_user.organization_id:
        query = query.filter(Farmer.fpo_id == current_user.organization_id)
        
    farmers = query.all()
    results = []
    for f in farmers:
        results.append(FarmerOut(
            id=f.id,
            farmer_id=f.farmer_id,
            user_id=f.user_id,
            full_name=f.full_name,
            phone_number=f.phone_number,
            village=f.village,
            district=f.district,
            state=f.state,
            preferred_language=f.preferred_language,
            fpo_id=f.fpo_id,
            organization_name=f.organization.name if f.organization else None,
            registration_date=f.registration_date
        ))
    return results

@router.get("/{id_or_code}", response_model=FarmerOut)
def get_farmer(
    id_or_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Farmer)
    if id_or_code.isdigit():
        farmer = query.filter(Farmer.id == int(id_or_code)).first()
    else:
        farmer = query.filter(Farmer.farmer_id == id_or_code).first()

    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")

    # Access check: farmer can view own profile; FPO can view within org
    if current_user.role == UserRole.FARMER and current_user.farmer_profile.id != farmer.id:
        raise HTTPException(status_code=403, detail="Not authorized to view other farmer records")
    if current_user.role == UserRole.FPO_ADMIN and current_user.organization_id and farmer.fpo_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Farmer does not belong to your FPO organization")

    return FarmerOut(
        id=farmer.id,
        farmer_id=farmer.farmer_id,
        user_id=farmer.user_id,
        full_name=farmer.full_name,
        phone_number=farmer.phone_number,
        village=farmer.village,
        district=farmer.district,
        state=farmer.state,
        preferred_language=farmer.preferred_language,
        fpo_id=farmer.fpo_id,
        organization_name=farmer.organization.name if farmer.organization else None,
        registration_date=farmer.registration_date
    )
