from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from ..database import get_db
from ..models.patient import Patient
from ..schemas.patient import PatientCreate, PatientUpdate, PatientResponse, PatientList
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("/", response_model=List[PatientList])
def get_patients(
    search: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Patient).filter(Patient.is_active == 1)
    if search:
        query = query.filter(
            or_(
                Patient.first_name.ilike(f"%{search}%"),
                Patient.last_name.ilike(f"%{search}%"),
                Patient.phone.ilike(f"%{search}%"),
                Patient.email.ilike(f"%{search}%"),
            )
        )
    return query.order_by(Patient.last_name).offset(skip).limit(limit).all()


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Pacienti nuk u gjet")
    return patient


@router.post("/", response_model=PatientResponse, status_code=201)
def create_patient(data: PatientCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if data.email:
        existing = db.query(Patient).filter(Patient.email == data.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email-i ekziston tashmë")
    patient = Patient(**data.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: int, data: PatientUpdate, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Pacienti nuk u gjet")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(patient, key, value)
    db.commit()
    db.refresh(patient)
    return patient


@router.delete("/{patient_id}")
def delete_patient(patient_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Pacienti nuk u gjet")
    patient.is_active = 0
    db.commit()
    return {"message": "Pacienti u fshi me sukses"}


@router.get("/{patient_id}/stats")
def get_patient_stats(patient_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    from ..models.appointment import Appointment, AppointmentStatus
    from ..models.medical_record import MedicalRecord

    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Pacienti nuk u gjet")

    total_appointments = len(patient.appointments)
    completed = sum(1 for a in patient.appointments if a.status == AppointmentStatus.completed)
    cancelled = sum(1 for a in patient.appointments if a.status == AppointmentStatus.cancelled)
    total_cost = sum(r.cost or 0 for r in patient.medical_records)
    unpaid = sum(r.cost or 0 for r in patient.medical_records if not r.is_paid)

    return {
        "total_appointments": total_appointments,
        "completed_appointments": completed,
        "cancelled_appointments": cancelled,
        "total_records": len(patient.medical_records),
        "total_cost": total_cost,
        "unpaid_amount": unpaid,
    }
