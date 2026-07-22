from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
from datetime import datetime
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)


def get_twilio_client():
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
        return None
    return Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)


def build_twiml_reminder(patient_name: str, doctor_name: str,
                          appointment_datetime: datetime, appointment_type: str) -> str:
    """Gjenero TwiML për thirrjen e kujtesës."""
    date_str = appointment_datetime.strftime("%d %B %Y").replace(
        "January", "janar").replace("February", "shkurt").replace(
        "March", "mars").replace("April", "prill").replace(
        "May", "maj").replace("June", "qershor").replace(
        "July", "korrik").replace("August", "gusht").replace(
        "September", "shtator").replace("October", "tetor").replace(
        "November", "nëntor").replace("December", "dhjetor")
    time_str = appointment_datetime.strftime("%H:%M")

    response = VoiceResponse()

    # Pauzë e shkurtër para mesazhit
    response.pause(length=1)

    # Mesazhi kryesor (shqip - Twilio përdor Alice me gjuhë të zgjedhur)
    message = (
        f"Pershendetje {patient_name}. "
        f"Ky eshte nje kujtues automatik nga Klinika Dentare. "
        f"Termini juaj eshte me daten {date_str}, ora {time_str}, "
        f"tek mjeku {doctor_name}, per {appointment_type}. "
        f"Ju lutem te jeni prezent 10 minuta para orarit. "
        f"Faleminderit dhe mirupafshim."
    )

    response.say(message, voice="alice", language="en-GB")

    # Përsërit mesazhin 1 herë
    response.pause(length=1)
    response.say(
        f"Pershendetje {patient_name}. "
        f"Termini juaj eshte me daten {date_str}, ora {time_str}, "
        f"tek mjeku {doctor_name}. Faleminderit.",
        voice="alice", language="en-GB"
    )

    return str(response)


def build_twiml_custom(message: str) -> str:
    """Gjenero TwiML me mesazh të personalizuar."""
    response = VoiceResponse()
    response.pause(length=1)
    response.say(message, voice="alice", language="en-GB")
    return str(response)


async def make_call(to_phone: str, twiml_url: str) -> dict:
    """Bëj thirrje telefonike përmes Twilio."""
    client = get_twilio_client()
    if not client:
        logger.warning("Twilio nuk është konfiguruar")
        return {"success": False, "error": "Twilio nuk është konfiguruar. Shto kredencialet në .env"}

    if not settings.TWILIO_PHONE_NUMBER:
        return {"success": False, "error": "TWILIO_PHONE_NUMBER mungon në .env"}

    try:
        call = client.calls.create(
            to=to_phone,
            from_=settings.TWILIO_PHONE_NUMBER,
            url=twiml_url,
            timeout=30,
        )
        logger.info(f"Call initiated to {to_phone}: SID={call.sid}")
        return {"success": True, "call_sid": call.sid, "status": call.status}
    except Exception as e:
        logger.error(f"Call failed to {to_phone}: {e}")
        return {"success": False, "error": str(e)}


async def make_reminder_call(to_phone: str, patient_name: str, doctor_name: str,
                              appointment_datetime: datetime, appointment_type: str,
                              appointment_id: int) -> dict:
    """Bëj thirrje kujtese për termin - përdor webhook URL."""
    twiml_url = (
        f"{settings.PUBLIC_BASE_URL}/api/v1/calls/twiml/reminder/{appointment_id}"
    )
    return await make_call(to_phone, twiml_url)


async def make_custom_call(to_phone: str, message: str) -> dict:
    """Bëj thirrje me mesazh të personalizuar."""
    twiml_url = (
        f"{settings.PUBLIC_BASE_URL}/api/v1/calls/twiml/custom"
        f"?message={message.replace(' ', '+')}"
    )
    return await make_call(to_phone, twiml_url)
