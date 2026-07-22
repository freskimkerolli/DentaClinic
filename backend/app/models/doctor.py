from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    specialization = Column(String(200), nullable=False, default="Dentist i Përgjithshëm")
    license_number = Column(String(50), nullable=True)
    bio = Column(Text, nullable=True)
    # Working hours: {"monday": {"start": "08:00", "end": "17:00"}, ...}
    working_hours = Column(JSON, nullable=True)
    # Available days: list of day names
    available_days = Column(JSON, nullable=True, default=list)
    appointment_duration_minutes = Column(Integer, default=30)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    appointments = relationship("Appointment", back_populates="doctor")

    @property
    def full_name(self):
        return f"Dr. {self.first_name} {self.last_name}"
