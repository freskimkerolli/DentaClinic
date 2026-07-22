from sqlalchemy.orm import Session

from ..models.patient import Patient


def find_or_create_patient(db: Session, phone: str, first_name: str, last_name: str) -> Patient:
    """Gjen pacientin sipas numrit të telefonit, ose e krijon nëse nuk ekziston."""
    patient = db.query(Patient).filter(Patient.phone == phone).first()
    if patient:
        return patient

    patient = Patient(first_name=first_name, last_name=last_name, phone=phone)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient
