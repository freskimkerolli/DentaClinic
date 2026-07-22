from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..models.appointment import AppointmentStatus, AppointmentType


class AppointmentBase(BaseModel):
    patient_id: int
    doctor_id: int
    appointment_datetime: datetime
    duration_minutes: int = 30
    appointment_type: AppointmentType = AppointmentType.checkup
    reason: Optional[str] = None
    notes: Optional[str] = None


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentUpdate(BaseModel):
    appointment_datetime: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    appointment_type: Optional[AppointmentType] = None
    status: Optional[AppointmentStatus] = None
    reason: Optional[str] = None
    notes: Optional[str] = None
    treatment_notes: Optional[str] = None


class PatientInfo(BaseModel):
    id: int
    first_name: str
    last_name: str
    phone: str
    email: Optional[str]

    class Config:
        from_attributes = True


class DoctorInfo(BaseModel):
    id: int
    first_name: str
    last_name: str
    specialization: str

    class Config:
        from_attributes = True


class AppointmentResponse(AppointmentBase):
    id: int
    status: AppointmentStatus
    treatment_notes: Optional[str]
    reminder_sent: bool
    created_at: datetime
    updated_at: datetime
    patient: Optional[PatientInfo]
    doctor: Optional[DoctorInfo]

    class Config:
        from_attributes = True
