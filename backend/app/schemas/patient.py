from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime
from ..models.patient import Gender, BloodType


class PatientBase(BaseModel):
    first_name: str
    last_name: str
    phone: str
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[Gender] = None
    blood_type: Optional[BloodType] = BloodType.unknown
    address: Optional[str] = None
    city: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    allergies: Optional[str] = None
    notes: Optional[str] = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[Gender] = None
    blood_type: Optional[BloodType] = None
    address: Optional[str] = None
    city: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    allergies: Optional[str] = None
    notes: Optional[str] = None


class PatientResponse(PatientBase):
    id: int
    full_name: str
    is_active: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PatientList(BaseModel):
    id: int
    first_name: str
    last_name: str
    full_name: str
    phone: str
    email: Optional[str]
    date_of_birth: Optional[date]
    city: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
