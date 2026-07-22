import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)


def build_reminder_email_html(patient_name: str, doctor_name: str, appointment_datetime: datetime,
                               appointment_type: str, clinic_name: str, clinic_phone: str,
                               clinic_address: str) -> str:
    date_str = appointment_datetime.strftime("%d/%m/%Y")
    time_str = appointment_datetime.strftime("%H:%M")
    return f"""
    <!DOCTYPE html>
    <html lang="sq">
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; background: #f5f5f5; margin: 0; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 10px;
                          box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden; }}
            .header {{ background: linear-gradient(135deg, #2563eb, #1d4ed8); color: white;
                       padding: 30px; text-align: center; }}
            .header h1 {{ margin: 0; font-size: 24px; }}
            .header p {{ margin: 5px 0 0; opacity: 0.9; }}
            .body {{ padding: 30px; }}
            .info-box {{ background: #eff6ff; border-left: 4px solid #2563eb; padding: 20px;
                         border-radius: 5px; margin: 20px 0; }}
            .info-row {{ display: flex; margin: 10px 0; }}
            .info-label {{ font-weight: bold; color: #374151; min-width: 140px; }}
            .info-value {{ color: #4b5563; }}
            .reminder-badge {{ background: #fef3c7; border: 1px solid #f59e0b; color: #92400e;
                               padding: 10px 15px; border-radius: 5px; text-align: center;
                               font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f9fafb; padding: 20px; text-align: center;
                       color: #6b7280; font-size: 14px; border-top: 1px solid #e5e7eb; }}
            .contact {{ margin-top: 10px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🦷 {clinic_name}</h1>
                <p>Kujtesë për Termin</p>
            </div>
            <div class="body">
                <p>I/E nderuar <strong>{patient_name}</strong>,</p>
                <p>Ju kujtojmë se keni një termin të planifikuar <strong>sot</strong>:</p>

                <div class="info-box">
                    <div class="info-row">
                        <span class="info-label">📅 Data:</span>
                        <span class="info-value">{date_str}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">⏰ Ora:</span>
                        <span class="info-value">{time_str}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">👨‍⚕️ Mjeku:</span>
                        <span class="info-value">{doctor_name}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">🔬 Lloji:</span>
                        <span class="info-value">{appointment_type}</span>
                    </div>
                </div>

                <div class="reminder-badge">
                    ⏳ Termini juaj është brenda 2 orëve!
                </div>

                <p>Ju lutemi të jeni prezent 10 minuta para orarit të caktuar.</p>
                <p>Nëse keni nevojë të anuloni ose ndryshoni terminin, ju lutemi kontaktoni klinikën sa më shpejt të jetë e mundur.</p>
            </div>
            <div class="footer">
                <strong>{clinic_name}</strong>
                <div class="contact">
                    📍 {clinic_address} | 📞 {clinic_phone}
                </div>
                <div style="margin-top: 10px; font-size: 12px; color: #9ca3af;">
                    Ky mesazh është dërguar automatikisht. Ju lutemi mos i përgjigjeni.
                </div>
            </div>
        </div>
    </body>
    </html>
    """


async def send_email(to_email: str, subject: str, html_content: str,
                     plain_text: Optional[str] = None) -> bool:
    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        logger.warning("SMTP not configured, skipping email send")
        return False

    try:
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
        message["To"] = to_email

        if plain_text:
            message.attach(MIMEText(plain_text, "plain", "utf-8"))
        message.attach(MIMEText(html_content, "html", "utf-8"))

        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            start_tls=True,
            username=settings.SMTP_USERNAME,
            password=settings.SMTP_PASSWORD,
        )
        logger.info(f"Email sent successfully to {to_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return False


async def send_appointment_reminder(patient_name: str, patient_email: str,
                                     doctor_name: str, appointment_datetime: datetime,
                                     appointment_type: str) -> bool:
    subject = f"⏰ Kujtesë Termini - {settings.CLINIC_NAME}"
    html = build_reminder_email_html(
        patient_name=patient_name,
        doctor_name=doctor_name,
        appointment_datetime=appointment_datetime,
        appointment_type=appointment_type,
        clinic_name=settings.CLINIC_NAME,
        clinic_phone=settings.CLINIC_PHONE,
        clinic_address=settings.CLINIC_ADDRESS,
    )
    plain = (f"Përshëndetje {patient_name},\n\n"
             f"Ju kujtojmë për terminin tuaj:\n"
             f"Data: {appointment_datetime.strftime('%d/%m/%Y')}\n"
             f"Ora: {appointment_datetime.strftime('%H:%M')}\n"
             f"Mjeku: {doctor_name}\n"
             f"Lloji: {appointment_type}\n\n"
             f"Ju faleminderit,\n{settings.CLINIC_NAME}")
    return await send_email(patient_email, subject, html, plain)


async def send_appointment_confirmation(patient_name: str, patient_email: str,
                                         doctor_name: str, appointment_datetime: datetime,
                                         appointment_type: str) -> bool:
    subject = f"✅ Konfirmim Termini - {settings.CLINIC_NAME}"
    date_str = appointment_datetime.strftime("%d/%m/%Y")
    time_str = appointment_datetime.strftime("%H:%M")
    html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #2563eb; color: white; padding: 20px; text-align: center;">
            <h2>✅ Termini u Konfirmua</h2>
        </div>
        <div style="padding: 20px;">
            <p>I/E nderuar <strong>{patient_name}</strong>,</p>
            <p>Termini juaj u konfirmua me sukses:</p>
            <ul>
                <li><strong>Data:</strong> {date_str}</li>
                <li><strong>Ora:</strong> {time_str}</li>
                <li><strong>Mjeku:</strong> {doctor_name}</li>
                <li><strong>Lloji:</strong> {appointment_type}</li>
            </ul>
            <p>Do të merrni një kujtesë 2 orë para terminit.</p>
        </div>
        <div style="background: #f3f4f6; padding: 15px; text-align: center; color: #6b7280;">
            {settings.CLINIC_NAME} | {settings.CLINIC_PHONE}
        </div>
    </div>
    """
    return await send_email(patient_email, subject, html)


async def send_appointment_cancellation(patient_name: str, patient_email: str,
                                         appointment_datetime: datetime) -> bool:
    subject = f"❌ Anulim Termini - {settings.CLINIC_NAME}"
    date_str = appointment_datetime.strftime("%d/%m/%Y %H:%M")
    html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #dc2626; color: white; padding: 20px; text-align: center;">
            <h2>❌ Termini u Anulua</h2>
        </div>
        <div style="padding: 20px;">
            <p>I/E nderuar <strong>{patient_name}</strong>,</p>
            <p>Termini juaj për datën <strong>{date_str}</strong> u anulua.</p>
            <p>Nëse dëshironi të caktoni një termin të ri, ju lutemi kontaktoni klinikën.</p>
        </div>
        <div style="background: #f3f4f6; padding: 15px; text-align: center; color: #6b7280;">
            {settings.CLINIC_NAME} | {settings.CLINIC_PHONE}
        </div>
    </div>
    """
    return await send_email(patient_email, subject, html)
