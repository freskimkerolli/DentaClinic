from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta

from ..models.appointment import Appointment, AppointmentStatus, AppointmentType
from ..models.patient import Patient
from ..models.doctor import Doctor


def create_appointment_record(
    db: Session,
    patient_id: int,
    doctor_id: int,
    appointment_datetime: datetime,
    appointment_type,
    reason: str | None = None,
    duration_minutes: int | None = None,
    notes: str | None = None,
) -> Appointment:
    """Krijon një termin të ri. Hedh ValueError nëse pacienti/mjeku nuk ekziston ose ka konflikt."""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise ValueError("Pacienti nuk u gjet")

    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise ValueError("Mjeku nuk u gjet")

    if not isinstance(appointment_type, AppointmentType):
        try:
            appointment_type = AppointmentType(appointment_type)
        except ValueError:
            raise ValueError(f"Lloj termini i panjohur: {appointment_type}")

    conflict = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.appointment_datetime == appointment_datetime,
        Appointment.status.notin_([AppointmentStatus.cancelled]),
    ).first()
    if conflict:
        raise ValueError("Mjeku ka një termin tjetër në këtë orë")

    appointment = Appointment(
        patient_id=patient_id,
        doctor_id=doctor_id,
        appointment_datetime=appointment_datetime,
        appointment_type=appointment_type,
        reason=reason,
        notes=notes,
    )
    if duration_minutes is not None:
        appointment.duration_minutes = duration_minutes
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


def get_availability(db: Session, doctor_id: int, check_date: date) -> dict:
    """Kthen orët e lira të një mjeku për një datë. Hedh ValueError nëse mjeku nuk ekziston."""
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise ValueError("Mjeku nuk u gjet")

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
        current = current + timedelta(minutes=duration)

    return {"available": True, "slots": slots, "doctor": doctor.full_name}
