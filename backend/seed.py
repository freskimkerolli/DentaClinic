# -*- coding: utf-8 -*-
"""Inicializo databazën me te dhena testimi."""
import sys
import os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(__file__))

from app.database import engine, SessionLocal, Base
from app.models import User, Patient, Doctor, Appointment, MedicalRecord
from app.models.user import UserRole
from app.models.patient import Gender, BloodType
from app.models.appointment import AppointmentType, AppointmentStatus
from app.models.medical_record import RecordType
from app.core.security import get_password_hash
from datetime import datetime, date, timedelta

Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    # Admin user
    if not db.query(User).filter(User.email == "admin@klinika.al").first():
        db.add(User(
            email="admin@klinika.al",
            full_name="Admin Klinika",
            hashed_password=get_password_hash("admin123"),
            role=UserRole.admin,
        ))
        print("[OK] Admin user created: admin@klinika.al / admin123")

    # Doctors
    doctor1 = db.query(Doctor).filter(Doctor.email == "dr.hoxha@klinika.al").first()
    if not doctor1:
        doctor1 = Doctor(
            first_name="Arben", last_name="Hoxha",
            email="dr.hoxha@klinika.al", phone="+383 44 111 222",
            specialization="Ortodontik",
            bio="Dr. Hoxha ka 15 vjet eksperience ne ortodontike.",
            working_hours={
                "monday": {"start": "08:00", "end": "17:00"},
                "tuesday": {"start": "08:00", "end": "17:00"},
                "wednesday": {"start": "08:00", "end": "17:00"},
                "thursday": {"start": "08:00", "end": "17:00"},
                "friday": {"start": "08:00", "end": "15:00"},
            },
            available_days=["monday", "tuesday", "wednesday", "thursday", "friday"],
            appointment_duration_minutes=30,
        )
        db.add(doctor1)
        print("[OK] Doctor 1 created: Dr. Arben Hoxha")

    doctor2 = db.query(Doctor).filter(Doctor.email == "dr.krasniqi@klinika.al").first()
    if not doctor2:
        doctor2 = Doctor(
            first_name="Mirlinda", last_name="Krasniqi",
            email="dr.krasniqi@klinika.al", phone="+383 44 333 444",
            specialization="Dentist i Pergjithshem",
            bio="Dr. Krasniqi specializohet ne trajtimin e femijeve dhe estetiken dentare.",
            working_hours={
                "monday": {"start": "09:00", "end": "18:00"},
                "tuesday": {"start": "09:00", "end": "18:00"},
                "thursday": {"start": "09:00", "end": "18:00"},
                "friday": {"start": "09:00", "end": "18:00"},
                "saturday": {"start": "09:00", "end": "13:00"},
            },
            available_days=["monday", "tuesday", "thursday", "friday", "saturday"],
            appointment_duration_minutes=45,
        )
        db.add(doctor2)
        print("[OK] Doctor 2 created: Dr. Mirlinda Krasniqi")

    db.flush()

    # Patients
    patients_data = [
        {"first_name": "Besnik", "last_name": "Gashi", "phone": "+383 44 555 111",
         "email": "besnik@email.com", "date_of_birth": date(1985, 3, 15), "gender": Gender.male,
         "city": "Prishtine", "allergies": "Penicilline"},
        {"first_name": "Flutura", "last_name": "Berisha", "phone": "+383 44 555 222",
         "email": "flutura@email.com", "date_of_birth": date(1992, 7, 22), "gender": Gender.female,
         "city": "Prizren"},
        {"first_name": "Liridon", "last_name": "Morina", "phone": "+383 44 555 333",
         "date_of_birth": date(1978, 11, 5), "gender": Gender.male, "city": "Ferizaj"},
        {"first_name": "Valbona", "last_name": "Aliu", "phone": "+383 44 555 444",
         "email": "valbona@email.com", "date_of_birth": date(2001, 2, 18), "gender": Gender.female,
         "city": "Peje"},
        {"first_name": "Gentian", "last_name": "Mustafa", "phone": "+383 44 555 555",
         "date_of_birth": date(1968, 8, 30), "gender": Gender.male, "city": "Mitrovice",
         "notes": "Pacient me ankth ndaj dentistit"},
    ]

    created_patients = []
    for pd in patients_data:
        if not db.query(Patient).filter(Patient.phone == pd["phone"]).first():
            p = Patient(**pd)
            db.add(p)
            db.flush()
            created_patients.append(p)
            print(f"[OK] Patient created: {p.full_name}")
        else:
            p = db.query(Patient).filter(Patient.phone == pd["phone"]).first()
            created_patients.append(p)

    # Appointments
    now = datetime.now()
    today = now.date()
    d1 = db.query(Doctor).filter(Doctor.email == "dr.hoxha@klinika.al").first()
    d2 = db.query(Doctor).filter(Doctor.email == "dr.krasniqi@klinika.al").first()

    appts = [
        {"patient": created_patients[0], "doctor": d1, "offset_hours": 1,
         "type": AppointmentType.checkup, "status": AppointmentStatus.confirmed},
        {"patient": created_patients[1], "doctor": d2, "offset_hours": 2,
         "type": AppointmentType.cleaning, "status": AppointmentStatus.scheduled},
        {"patient": created_patients[2], "doctor": d1, "offset_hours": 3,
         "type": AppointmentType.filling, "status": AppointmentStatus.scheduled},
        {"patient": created_patients[3], "doctor": d2, "offset_hours": -3,
         "type": AppointmentType.whitening, "status": AppointmentStatus.completed},
        {"patient": created_patients[4], "doctor": d1, "offset_days": 1, "offset_hours": 0,
         "type": AppointmentType.consultation, "status": AppointmentStatus.scheduled},
    ]

    for a in appts:
        offset = timedelta(hours=a.get("offset_hours", 0), days=a.get("offset_days", 0))
        dt = datetime.combine(today, datetime.min.time()).replace(hour=9) + offset
        if not db.query(Appointment).filter(
            Appointment.patient_id == a["patient"].id,
            Appointment.appointment_datetime == dt
        ).first():
            apt = Appointment(
                patient_id=a["patient"].id,
                doctor_id=a["doctor"].id,
                appointment_datetime=dt,
                appointment_type=a["type"],
                status=a["status"],
                duration_minutes=30,
            )
            db.add(apt)
            print(f"[OK] Appointment: {a['patient'].full_name} @ {dt.strftime('%H:%M')}")

    # Medical records
    if created_patients and not db.query(MedicalRecord).filter(MedicalRecord.patient_id == created_patients[0].id).first():
        db.add(MedicalRecord(
            patient_id=created_patients[0].id,
            doctor_id=d1.id if d1 else None,
            record_type=RecordType.diagnosis,
            title="Karies ne dhembin #36",
            diagnosis="Karies i nivelit 2 ne molar inferior te majte",
            treatment="Mbushje kompozite",
            prescription="Ibuprofen 400mg",
            cost=45.0, is_paid=1,
            record_date=datetime.now() - timedelta(days=30),
        ))
        print("[OK] Medical record created")

    db.commit()
    print("")
    print("Databaza u inicializua me sukses!")
    print("Credentials: admin@klinika.al / admin123")

except Exception as e:
    print(f"Error: {e}")
    db.rollback()
    raise
finally:
    db.close()
