from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.medical_record import MedicalRecord
from ..schemas.medical_record import MedicalRecordCreate, MedicalRecordUpdate, MedicalRecordResponse
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/medical-records", tags=["medical-records"])


@router.get("/patient/{patient_id}", response_model=List[MedicalRecordResponse])
def get_patient_records(
    patient_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    return db.query(MedicalRecord).filter(
        MedicalRecord.patient_id == patient_id
    ).order_by(MedicalRecord.record_date.desc()).all()


@router.get("/{record_id}", response_model=MedicalRecordResponse)
def get_record(record_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    record = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Rekord nuk u gjet")
    return record


@router.post("/", response_model=MedicalRecordResponse, status_code=201)
def create_record(
    data: MedicalRecordCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    record = MedicalRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/{record_id}", response_model=MedicalRecordResponse)
def update_record(
    record_id: int, data: MedicalRecordUpdate,
    db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    record = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Rekord nuk u gjet")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    record = db.query(MedicalRecord).filter(MedicalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Rekord nuk u gjet")
    db.delete(record)
    db.commit()
    return {"message": "Rekord u fshi me sukses"}
