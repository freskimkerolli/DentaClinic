from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base


class CallSessionStatus(str, enum.Enum):
    in_progress = "in_progress"
    completed = "completed"
    escalated = "escalated"
    failed = "failed"


class CallSession(Base):
    __tablename__ = "call_sessions"

    id = Column(Integer, primary_key=True, index=True)
    call_sid = Column(String(64), unique=True, index=True, nullable=False)
    phone_number = Column(String(20), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    status = Column(Enum(CallSessionStatus), default=CallSessionStatus.in_progress)
    transcript = Column(JSON, default=list)
    turns = Column(Integer, default=0)
    created_appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    patient = relationship("Patient")
    created_appointment = relationship("Appointment")
