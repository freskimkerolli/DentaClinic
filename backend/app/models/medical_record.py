from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum, Float, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base


class RecordType(str, enum.Enum):
    diagnosis = "Diagnozë"
    treatment = "Trajtim"
    prescription = "Recetë"
    xray = "Radiografi"
    lab_result = "Rezultat Laboratori"
    surgery = "Kirurgji"
    note = "Shënim"


class ToothCondition(str, enum.Enum):
    healthy = "Shëndetshëm"
    cavity = "Karies"
    filled = "Mbushur"
    extracted = "Hequr"
    crown = "Kurorë"
    implant = "Implant"
    root_canal = "Kanal Rrënjor"
    fractured = "Plasaritur"


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=True)
    record_type = Column(Enum(RecordType), default=RecordType.note)
    title = Column(String(300), nullable=False)
    description = Column(Text, nullable=True)
    diagnosis = Column(Text, nullable=True)
    treatment = Column(Text, nullable=True)
    prescription = Column(Text, nullable=True)
    # Tooth map: {"11": "cavity", "21": "filled", ...}
    tooth_chart = Column(JSON, nullable=True)
    cost = Column(Float, nullable=True)
    is_paid = Column(Integer, default=0)
    attachments = Column(JSON, nullable=True)
    record_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    patient = relationship("Patient", back_populates="medical_records")
    doctor = relationship("Doctor")
