from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from ..database import get_db
from ..models.doctor import Doctor
from ..schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse
from .auth import get_current_user
from ..models.user import User
from ..services import appointment_service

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
    try:
        return appointment_service.get_availability(db, doctor_id, check_date)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
