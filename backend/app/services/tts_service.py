from gtts import gTTS
from datetime import datetime
import os
import hashlib
import logging

logger = logging.getLogger(__name__)

AUDIO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "audio_cache")
os.makedirs(AUDIO_DIR, exist_ok=True)

MONTHS_SQ = {
    1: "janar", 2: "shkurt", 3: "mars", 4: "prill", 5: "maj",
    6: "qershor", 7: "korrik", 8: "gusht", 9: "shtator",
    10: "tetor", 11: "nëntor", 12: "dhjetor"
}


def format_date_sq(dt: datetime) -> str:
    return f"{dt.day} {MONTHS_SQ[dt.month]} {dt.year}"


def format_time_sq(dt: datetime) -> str:
    return f"{dt.hour:02d} e {dt.minute:02d}" if dt.minute else f"ora {dt.hour:02d}:00"


def build_reminder_text(patient_name: str, doctor_name: str,
                         appointment_datetime: datetime, appointment_type: str) -> str:
    date_str = format_date_sq(appointment_datetime)
    time_str = appointment_datetime.strftime("%H:%M")
    return (
        f"Përshëndetje, {patient_name}. "
        f"Ky është një kujtues automatik nga Klinika Dentare. "
        f"Termini juaj tek {doctor_name}, "
        f"për {appointment_type}, "
        f"është me datën {date_str}, ora {time_str}. "
        f"Ju lutemi të jeni prezent dhjetë minuta para orarit. "
        f"Faleminderit dhe mirupafshim."
    )


def generate_audio(text: str, file_id: str) -> str | None:
    """Gjenero skedar MP3 nga teksti. Kthen path-in e skedarit."""
    filename = f"{file_id}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)

    if os.path.exists(filepath):
        return filepath

    try:
        tts = gTTS(text=text, lang="sq", slow=False)
        tts.save(filepath)
        logger.info(f"Audio generated: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"gTTS error: {e}")
        return None


def generate_reminder_audio(appointment_id: int, patient_name: str, doctor_name: str,
                              appointment_datetime: datetime, appointment_type: str) -> str | None:
    text = build_reminder_text(patient_name, doctor_name, appointment_datetime, appointment_type)
    file_id = f"reminder_{appointment_id}"
    return generate_audio(text, file_id)


def generate_custom_audio(message: str) -> str | None:
    file_id = "custom_" + hashlib.md5(message.encode()).hexdigest()[:8]
    return generate_audio(message, file_id)
