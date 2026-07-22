from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from ..database import get_db
from ..models.doctor import Doctor
from ..models.patient import Patient
from ..models.appointment import Appointment, AppointmentStatus
from ..services.ai_service import chat_with_ai, generate_patient_summary
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/ai", tags=["ai"])


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]


class PatientSummaryRequest(BaseModel):
    patient_id: int


@router.post("/chat")
async def ai_chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    doctors = db.query(Doctor).filter(Doctor.is_active == True).all()
    doctors_info = "\n".join([
        f"- {d.full_name} ({d.specialization}), disponueshëm: {', '.join(d.available_days or [])}"
        for d in doctors
    ]) or "Nuk ka mjekë të regjistruar"

    today = date.today()
    from datetime import datetime
    todays = db.query(Appointment).filter(
        Appointment.appointment_datetime >= datetime.combine(today, datetime.min.time()),
        Appointment.appointment_datetime <= datetime.combine(today, datetime.max.time()),
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).all()
    todays_info = "\n".join([
        f"- {a.appointment_datetime.strftime('%H:%M')}: {a.patient.full_name if a.patient else 'N/A'} tek {a.doctor.full_name if a.doctor else 'N/A'}"
        for a in todays
    ]) or "Nuk ka termine sot"

    messages = [{"role": m.role, "content": m.content} for m in request.messages]

    response = await chat_with_ai(
        messages=messages,
        doctors_info=doctors_info,
        todays_appointments=todays_info,
    )
    return {"response": response}


@router.post("/patient-summary")
async def patient_summary(
    request: PatientSummaryRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    patient = db.query(Patient).filter(Patient.id == request.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Pacienti nuk u gjet")

    from datetime import date as date_type
    from dateutil.relativedelta import relativedelta

    age = None
    if patient.date_of_birth:
        today = date_type.today()
        try:
            age = relativedelta(today, patient.date_of_birth).years
        except Exception:
            age = None

    patient_data = {
        "full_name": patient.full_name,
        "age": age,
        "allergies": patient.allergies,
        "blood_type": patient.blood_type.value if patient.blood_type else None,
    }

    appointments_data = [
        {
            "date": a.appointment_datetime.strftime("%d/%m/%Y"),
            "type": a.appointment_type.value,
            "status": a.status.value,
        }
        for a in patient.appointments[-10:]
    ]

    records_data = [
        {
            "date": r.record_date.strftime("%d/%m/%Y"),
            "title": r.title,
            "type": r.record_type.value,
        }
        for r in patient.medical_records[-10:]
    ]

    summary = await generate_patient_summary(patient_data, appointments_data, records_data)
    return {"summary": summary, "patient_name": patient.full_name}
