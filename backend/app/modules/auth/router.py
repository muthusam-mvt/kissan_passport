from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.core.deps import get_current_user
from app.models.user import User, UserRole
from app.models.farmer import Farmer
from app.models.organization import Organization
from app.schemas.auth import (
    UserCreate, LoginRequest, TokenResponse, UserOut,
    FarmerRegisterRequest, FpoRegisterRequest, BuyerRegisterRequest, UserProfileUpdate
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register/farmer", response_model=TokenResponse)
def register_farmer(body: FarmerRegisterRequest, db: Session = Depends(get_db)):
    # Check phone
    existing = db.query(User).filter(User.phone_number == body.phone_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="User with this mobile number already exists")

    # Resolve FPO
    fpo = None
    if body.organization_id:
        fpo = db.query(Organization).filter(Organization.id == body.organization_id).first()
    if not fpo:
        fpo = db.query(Organization).first()

    user = User(
        phone_number=body.phone_number,
        hashed_password=hash_password(body.password),
        full_name=body.full_name,
        role=UserRole.FARMER,
        organization_id=fpo.id if fpo else None,
        is_active=True
    )
    db.add(user)
    db.flush()

    farmer_count = db.query(Farmer).count() + 1
    farmer_id_str = f"KP-FMR-{datetime.utcnow().year}-{farmer_count:04d}"

    farmer = Farmer(
        farmer_id=farmer_id_str,
        user_id=user.id,
        full_name=body.full_name,
        phone_number=body.phone_number,
        village=body.village,
        district=body.district,
        state=body.state,
        preferred_language=body.preferred_language,
        fpo_id=fpo.id if fpo else None,
        registration_date=datetime.utcnow()
    )
    db.add(farmer)
    db.commit()
    db.refresh(user)

    token = create_access_token(
        subject=user.id,
        role=user.role.value,
        extra_claims={
            "phone_number": user.phone_number,
            "full_name": user.full_name,
            "organization_id": user.organization_id,
            "farmer_id": farmer_id_str
        }
    )
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        full_name=user.full_name,
        organization_id=user.organization_id,
        farmer_id=farmer_id_str
    )

@router.post("/register/fpo", response_model=TokenResponse)
def register_fpo(body: FpoRegisterRequest, db: Session = Depends(get_db)):
    # Check phone & FPO code
    existing_phone = db.query(User).filter(User.phone_number == body.phone_number).first()
    if existing_phone:
        raise HTTPException(status_code=400, detail="User with this phone number already exists")

    existing_org = db.query(Organization).filter(Organization.code == body.organization_code).first()
    if existing_org:
        raise HTTPException(status_code=400, detail="Organization with this code already exists")

    org = Organization(
        name=body.organization_name,
        code=body.organization_code,
        contact_person=body.contact_person,
        phone=body.phone_number,
        email=body.email,
        village=body.village,
        district=body.district,
        state=body.state,
        is_active=True
    )
    db.add(org)
    db.flush()

    user = User(
        phone_number=body.phone_number,
        email=body.email,
        hashed_password=hash_password(body.password),
        full_name=body.contact_person,
        role=UserRole.FPO_ADMIN,
        organization_id=org.id,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(
        subject=user.id,
        role=user.role.value,
        extra_claims={
            "phone_number": user.phone_number,
            "full_name": user.full_name,
            "organization_id": org.id
        }
    )
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        full_name=user.full_name,
        organization_id=org.id
    )

@router.post("/register/buyer", response_model=TokenResponse)
def register_buyer(body: BuyerRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.phone_number == body.phone_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="User with this mobile number already exists")

    user = User(
        phone_number=body.phone_number,
        email=body.email,
        hashed_password=hash_password(body.password),
        full_name=f"{body.contact_person} ({body.company_name})",
        role=UserRole.BUYER,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(
        subject=user.id,
        role=user.role.value,
        extra_claims={
            "phone_number": user.phone_number,
            "full_name": user.full_name
        }
    )
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        full_name=user.full_name
    )

@router.post("/login", response_model=TokenResponse)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone_number == login_data.phone_number).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone number or password"
        )
    
    # Real password verification (no static shortcut)
    if not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone number or password"
        )
        
    farmer_id_str = None
    if user.farmer_profile:
        farmer_id_str = user.farmer_profile.farmer_id

    access_token = create_access_token(
        subject=user.id,
        role=user.role.value,
        extra_claims={
            "phone_number": user.phone_number,
            "full_name": user.full_name,
            "organization_id": user.organization_id,
            "farmer_id": farmer_id_str
        }
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        full_name=user.full_name,
        organization_id=user.organization_id,
        farmer_id=farmer_id_str
    )

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    fpo_name = current_user.organization.name if current_user.organization else None
    farmer_data = None
    if current_user.farmer_profile:
        fp = current_user.farmer_profile
        farmer_data = {
            "farmer_id": fp.farmer_id,
            "village": fp.village,
            "district": fp.district,
            "state": fp.state,
            "preferred_language": fp.preferred_language,
            "registration_date": fp.registration_date
        }

    return {
        "id": current_user.id,
        "phone_number": current_user.phone_number,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "organization_id": current_user.organization_id,
        "organization_name": fpo_name,
        "farmer_profile": farmer_data
    }

@router.put("/profile")
def update_profile(
    body: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if body.full_name:
        current_user.full_name = body.full_name
    if body.email:
        current_user.email = body.email
    if current_user.farmer_profile:
        fp = current_user.farmer_profile
        if body.village:
            fp.village = body.village
        if body.district:
            fp.district = body.district
        if body.preferred_language:
            fp.preferred_language = body.preferred_language
    db.commit()
    return {"message": "Profile updated successfully"}
