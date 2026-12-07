from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User, UserRole
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.schemas.farm import FarmCreate, FarmOut

router = APIRouter(prefix="/farms", tags=["Farms"])

@router.post("/", response_model=FarmOut)
def create_farm(
    farm_in: FarmCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != UserRole.FARMER or not current_user.farmer_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only registered farmers can add farm plots"
        )
    
    farmer = current_user.farmer_profile
    farm = Farm(
        farmer_id=farmer.id,
        farm_name=farm_in.farm_name,
        crop_type=farm_in.crop_type,
        area=farm_in.area,
        measurement_unit=farm_in.measurement_unit,
        village=farm_in.village,
        district=farm_in.district,
        latitude=farm_in.latitude,
        longitude=farm_in.longitude,
        boundary_geojson=farm_in.boundary_geojson
    )
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return farm

@router.get("/", response_model=List[FarmOut])
def list_farms(
    farmer_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Farm)
    if current_user.role == UserRole.FARMER:
        if not current_user.farmer_profile:
            return []
        query = query.filter(Farm.farmer_id == current_user.farmer_profile.id)
    elif current_user.role == UserRole.FPO_ADMIN:
        query = query.join(Farmer).filter(Farmer.fpo_id == current_user.organization_id)
        if farmer_id:
            query = query.filter(Farm.farmer_id == farmer_id)
    elif farmer_id:
        query = query.filter(Farm.farmer_id == farmer_id)

    return query.all()

@router.get("/{farm_id}", response_model=FarmOut)
def get_farm(
    farm_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    farm = db.query(Farm).filter(Farm.id == farm_id).first()
    if not farm:
        raise HTTPException(status_code=404, detail="Farm not found")

    if current_user.role == UserRole.FARMER and farm.farmer_id != current_user.farmer_profile.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this farm")

    return farm
