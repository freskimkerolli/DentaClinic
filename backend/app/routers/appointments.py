from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, date, timedelta
from ..database import get_db
from ..models.appointment import Appointment, AppointmentStatus
from ..models.patient import Patient
from ..models.doctor import Doctor
from ..schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from .auth import get_current_user
from ..models.user import User
from ..services import notification_service

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get("/", response_model=List[AppointmentResponse])
def get_appointments(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    doctor_id: Optional[int] = Query(None),
    patient_id: Optional[int] = Query(None),
    status: Optional[AppointmentStatus] = Query(None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Appointment).options(
        joinedload(Appointment.patient),
        joinedload(Appointment.doctor)
    )

    if start_date:
        query = query.filter(Appointment.appointment_datetime >= datetime.combine(start_date, datetime.min.time()))
    if end_date:
        query = query.filter(Appointment.appointment_datetime <= datetime.combine(end_date, datetime.max.time()))
    if doctor_id:
        query = query.filter(Appointment.doctor_id == doctor_id)
    if patient_id:
        query = query.filter(Appointment.patient_id == patient_id)
    if status:
        query = query.filter(Appointment.status == status)

    return query.order_by(Appointment.appointment_datetime).all()


@router.get("/today")
def get_todays_appointments(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    today = date.today()
    appointments = db.query(Appointment).options(
        joinedload(Appointment.patient),
        joinedload(Appointment.doctor)
    ).filter(
        Appointment.appointment_datetime >= datetime.combine(today, datetime.min.time()),
        Appointment.appointment_datetime <= datetime.combine(today, datetime.max.time()),
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).order_by(Appointment.appointment_datetime).all()
    return appointments


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(appointment_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    appointment = db.query(Appointment).options(
        joinedload(Appointment.patient),
        joinedload(Appointment.doctor)
    ).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Termini nuk u gjet")
    return appointment


@router.post("/", response_model=AppointmentResponse, status_code=201)
async def create_appointment(
    data: AppointmentCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    patient = db.query(Patient).filter(Patient.id == data.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Pacienti nuk u gjet")

    doctor = db.query(Doctor).filter(Doctor.id == data.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Mjeku nuk u gjet")

    conflict = db.query(Appointment).filter(
        Appointment.doctor_id == data.doctor_id,
        Appointment.appointment_datetime == data.appointment_datetime,
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).first()
    if conflict:
        raise HTTPException(status_code=400, detail="Mjeku ka një termin tjetër në këtë orë")

    appointment = Appointment(**data.model_dump())
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    if patient.email:
        try:
            await notification_service.send_appointment_confirmation(
                patient_name=patient.full_name,
                patient_email=patient.email,
                doctor_name=doctor.full_name,
                appointment_datetime=appointment.appointment_datetime,
                appointment_type=appointment.appointment_type.value,
            )
        except Exception:
            pass

    return db.query(Appointment).options(
        joinedload(Appointment.patient), joinedload(Appointment.doctor)
    ).filter(Appointment.id == appointment.id).first()


@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: int, data: AppointmentUpdate,
    db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Termini nuk u gjet")

    old_status = appointment.status
    was_rescheduled = data.appointment_datetime and data.appointment_datetime != appointment.appointment_datetime

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(appointment, key, value)

    if was_rescheduled:
        appointment.reminder_sent = False

    db.commit()
    db.refresh(appointment)

    patient = appointment.patient
    if patient and patient.email:
        try:
            if data.status == AppointmentStatus.cancelled and old_status != AppointmentStatus.cancelled:
                await notification_service.send_appointment_cancellation(
                    patient_name=patient.full_name,
                    patient_email=patient.email,
                    appointment_datetime=appointment.appointment_datetime,
                )
            elif was_rescheduled:
                await notification_service.send_appointment_confirmation(
                    patient_name=patient.full_name,
                    patient_email=patient.email,
                    doctor_name=appointment.doctor.full_name,
                    appointment_datetime=appointment.appointment_datetime,
                    appointment_type=appointment.appointment_type.value,
                )
        except Exception:
            pass

    return db.query(Appointment).options(
        joinedload(Appointment.patient), joinedload(Appointment.doctor)
    ).filter(Appointment.id == appointment.id).first()


@router.delete("/{appointment_id}")
async def cancel_appointment(
    appointment_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    appointment = db.query(Appointment).options(
        joinedload(Appointment.patient)
    ).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Termini nuk u gjet")

    appointment.status = AppointmentStatus.cancelled
    db.commit()

    if appointment.patient and appointment.patient.email:
        try:
            await notification_service.send_appointment_cancellation(
                patient_name=appointment.patient.full_name,
                patient_email=appointment.patient.email,
                appointment_datetime=appointment.appointment_datetime,
            )
        except Exception:
            pass

    return {"message": "Termini u anulua me sukses"}


@router.get("/stats/overview")
def get_stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    from ..models.patient import Patient
    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    total_patients = db.query(Patient).filter(Patient.is_active == 1).count()
    today_appointments = db.query(Appointment).filter(
        Appointment.appointment_datetime >= datetime.combine(today, datetime.min.time()),
        Appointment.appointment_datetime <= datetime.combine(today, datetime.max.time()),
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).count()
    week_appointments = db.query(Appointment).filter(
        Appointment.appointment_datetime >= datetime.combine(week_start, datetime.min.time()),
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).count()
    pending = db.query(Appointment).filter(
        Appointment.status == AppointmentStatus.scheduled,
        Appointment.appointment_datetime >= datetime.now(),
    ).count()

    return {
        "total_patients": total_patients,
        "today_appointments": today_appointments,
        "week_appointments": week_appointments,
        "pending_appointments": pending,
    }
