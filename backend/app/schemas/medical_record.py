from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from ..models.medical_record import RecordType


class MedicalRecordBase(BaseModel):
    patient_id: int
    doctor_id: Optional[int] = None
    appointment_id: Optional[int] = None
    record_type: RecordType = RecordType.note
    title: str
    description: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    prescription: Optional[str] = None
    tooth_chart: Optional[Dict[str, Any]] = None
    cost: Optional[float] = None
    is_paid: int = 0


class MedicalRecordCreate(MedicalRecordBase):
    pass


class MedicalRecordUpdate(BaseModel):
    record_type: Optional[RecordType] = None
    title: Optional[str] = None
    description: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    prescription: Optional[str] = None
    tooth_chart: Optional[Dict[str, Any]] = None
    cost: Optional[float] = None
    is_paid: Optional[int] = None


class MedicalRecordResponse(MedicalRecordBase):
    id: int
    record_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
