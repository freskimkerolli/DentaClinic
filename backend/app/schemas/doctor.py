from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, List, Any
from datetime import datetime


class DoctorBase(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    specialization: str = "Dentist i Përgjithshëm"
    license_number: Optional[str] = None
    bio: Optional[str] = None
    working_hours: Optional[Dict[str, Any]] = None
    available_days: Optional[List[str]] = None
    appointment_duration_minutes: int = 30


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    specialization: Optional[str] = None
    license_number: Optional[str] = None
    bio: Optional[str] = None
    working_hours: Optional[Dict[str, Any]] = None
    available_days: Optional[List[str]] = None
    appointment_duration_minutes: Optional[int] = None
    is_active: Optional[bool] = None


class DoctorResponse(DoctorBase):
    id: int
    full_name: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
