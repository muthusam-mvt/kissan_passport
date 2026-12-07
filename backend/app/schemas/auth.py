from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.user import UserRole

class UserBase(BaseModel):
    phone_number: str
    email: Optional[str] = None
    full_name: str
    role: UserRole

class UserCreate(UserBase):
    password: str
    organization_id: Optional[int] = None
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    preferred_language: Optional[str] = "mr"

class FarmerRegisterRequest(BaseModel):
    full_name: str
    phone_number: str
    password: str
    village: str
    district: str
    state: str = "Maharashtra"
    preferred_language: str = "mr"
    organization_id: Optional[int] = None

class FpoRegisterRequest(BaseModel):
    organization_name: str
    organization_code: str # e.g. "FPO-MH-PUN-002"
    contact_person: str
    phone_number: str
    email: Optional[str] = None
    password: str
    village: Optional[str] = None
    district: str
    state: str

class BuyerRegisterRequest(BaseModel):
    company_name: str
    contact_person: str
    phone_number: str
    email: Optional[str] = None
    password: str
    gstin: Optional[str] = None
    delivery_address: Optional[str] = None

class LoginRequest(BaseModel):
    phone_number: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: UserRole
    user_id: int
    full_name: str
    organization_id: Optional[int] = None
    farmer_id: Optional[str] = None

class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    organization_id: Optional[int] = None

    class Config:
        from_attributes = True

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    preferred_language: Optional[str] = None
