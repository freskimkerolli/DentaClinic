from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta
import pytz
import logging

from ..database import SessionLocal
from ..models.appointment import Appointment, AppointmentStatus
from ..models.notification import Notification, NotificationType, NotificationChannel
from .notification_service import send_appointment_reminder
from .call_service import make_reminder_call, get_twilio_client

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone=pytz.UTC)


async def check_and_send_reminders():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        reminder_window_start = now + timedelta(hours=1, minutes=50)
        reminder_window_end = now + timedelta(hours=2, minutes=10)

        appointments = db.query(Appointment).filter(
            Appointment.appointment_datetime >= reminder_window_start,
            Appointment.appointment_datetime <= reminder_window_end,
            Appointment.status.in_([AppointmentStatus.scheduled, AppointmentStatus.confirmed]),
            Appointment.reminder_sent == False
        ).all()

        for appointment in appointments:
            patient = appointment.patient
            doctor = appointment.doctor

            if not patient:
                appointment.reminder_sent = True
                continue

            try:
                # 1. Email reminder
                email_sent = False
                if patient.email:
                    email_sent = await send_appointment_reminder(
                        patient_name=patient.full_name,
                        patient_email=patient.email,
                        doctor_name=doctor.full_name if doctor else "Mjeku",
                        appointment_datetime=appointment.appointment_datetime,
                        appointment_type=appointment.appointment_type.value,
                    )
                    notification = Notification(
                        patient_id=patient.id,
                        appointment_id=appointment.id,
                        notification_type=NotificationType.appointment_reminder,
                        channel=NotificationChannel.email,
                        subject=f"Kujtese Termini - {appointment.appointment_datetime.strftime('%d/%m/%Y %H:%M')}",
                        message=f"Kujtese email per {patient.full_name}",
                        is_sent=email_sent,
                        sent_at=datetime.utcnow() if email_sent else None,
                        scheduled_for=appointment.appointment_datetime - timedelta(hours=2),
                    )
                    db.add(notification)

                # 2. Thirrje telefonike (nëse Twilio është konfiguruar dhe pacienti ka telefon)
                if patient.phone and get_twilio_client():
                    phone = patient.phone.replace(" ", "")
                    if not phone.startswith("+"):
                        phone = "+" + phone
                    call_result = await make_reminder_call(
                        to_phone=phone,
                        patient_name=patient.full_name,
                        doctor_name=doctor.full_name if doctor else "Mjeku",
                        appointment_datetime=appointment.appointment_datetime,
                        appointment_type=appointment.appointment_type.value,
                        appointment_id=appointment.id,
                    )
                    call_notif = Notification(
                        patient_id=patient.id,
                        appointment_id=appointment.id,
                        notification_type=NotificationType.appointment_reminder,
                        channel=NotificationChannel.sms,
                        subject="Thirrje Telefonike",
                        message=f"Thirrje per {patient.full_name} - {phone}",
                        is_sent=call_result.get("success", False),
                        sent_at=datetime.utcnow() if call_result.get("success") else None,
                        error_message=call_result.get("error"),
                    )
                    db.add(call_notif)
                    if call_result.get("success"):
                        logger.info(f"Call reminder sent to {phone} for appointment {appointment.id}")

                appointment.reminder_sent = True
                db.commit()

                if email_sent:
                    logger.info(f"Email reminder sent for appointment {appointment.id} to {patient.email}")
                else:
                    logger.info(f"No email sent for appointment {appointment.id} (no email or send failed)")

            except Exception as e:
                logger.error(f"Error processing reminder for appointment {appointment.id}: {e}")
                db.rollback()

    except Exception as e:
        logger.error(f"Error in reminder job: {e}")
    finally:
        db.close()


def start_scheduler():
    scheduler.add_job(
        check_and_send_reminders,
        trigger=IntervalTrigger(minutes=10),
        id="appointment_reminders",
        name="Send appointment reminders",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started - checking reminders every 10 minutes")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler stopped")
