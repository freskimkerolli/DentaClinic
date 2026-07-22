from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base


class NotificationType(str, enum.Enum):
    appointment_reminder = "reminder"
    appointment_confirmed = "confirmed"
    appointment_cancelled = "cancelled"
    appointment_rescheduled = "rescheduled"
    general = "general"


class NotificationChannel(str, enum.Enum):
    email = "email"
    sms = "sms"
    both = "both"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=True)
    notification_type = Column(Enum(NotificationType), default=NotificationType.appointment_reminder)
    channel = Column(Enum(NotificationChannel), default=NotificationChannel.email)
    subject = Column(String(300), nullable=True)
    message = Column(Text, nullable=False)
    is_sent = Column(Boolean, default=False)
    sent_at = Column(DateTime, nullable=True)
    scheduled_for = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="notifications")
    appointment = relationship("Appointment", back_populates="notifications")
