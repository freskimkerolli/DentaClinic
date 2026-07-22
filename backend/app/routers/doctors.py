from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, date
from ..database import get_db
from ..models.doctor import Doctor
from ..models.appointment import Appointment, AppointmentStatus
from ..schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/doctors", tags=["doctors"])


@router.get("/", response_model=List[DoctorResponse])
def get_doctors(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Doctor).filter(Doctor.is_active == True).order_by(Doctor.last_name).all()


@router.get("/{doctor_id}", response_model=DoctorResponse)
def get_doctor(doctor_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Mjeku nuk u gjet")
    return doctor


@router.post("/", response_model=DoctorResponse, status_code=201)
def create_doctor(data: DoctorCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    doctor = Doctor(**data.model_dump())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return doctor


@router.put("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(
    doctor_id: int, data: DoctorUpdate, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Mjeku nuk u gjet")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(doctor, key, value)
    db.commit()
    db.refresh(doctor)
    return doctor


@router.get("/{doctor_id}/availability")
def get_doctor_availability(
    doctor_id: int,
    check_date: date,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Mjeku nuk u gjet")

    day_name = check_date.strftime("%A").lower()
    working_hours = doctor.working_hours or {}
    day_hours = working_hours.get(day_name)

    if not day_hours:
        return {"available": False, "slots": [], "message": f"Mjeku nuk punon të {day_name}"}

    start_time = datetime.strptime(day_hours["start"], "%H:%M").time()
    end_time = datetime.strptime(day_hours["end"], "%H:%M").time()
    duration = doctor.appointment_duration_minutes

    existing_appointments = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.appointment_datetime >= datetime.combine(check_date, start_time),
        Appointment.appointment_datetime < datetime.combine(check_date, end_time),
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).all()

    booked_times = {a.appointment_datetime.time() for a in existing_appointments}

    slots = []
    current = datetime.combine(check_date, start_time)
    end = datetime.combine(check_date, end_time)
    while current < end:
        if current.time() not in booked_times and current > datetime.now():
            slots.append(current.strftime("%H:%M"))
        current = current + __import__("datetime").timedelta(minutes=duration)

    return {"available": True, "slots": slots, "doctor": doctor.full_name}
