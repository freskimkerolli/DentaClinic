from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import os

from ..database import get_db
from ..models.appointment import Appointment
from ..services.call_service import make_call, get_twilio_client
from ..services.tts_service import (
    generate_reminder_audio, generate_custom_audio,
    build_reminder_text, AUDIO_DIR
)
from ..core.config import settings
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/calls", tags=["calls"])


# ── Audio file serving (thirret nga Twilio) ───────────────────────────────────

@router.get("/audio/{filename}")
def serve_audio(filename: str):
    """Shërbej skedar audio për Twilio."""
    if not filename.endswith(".mp3") or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    filepath = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Audio not found")
    return FileResponse(filepath, media_type="audio/mpeg")


# ── TwiML Webhooks (thirren nga Twilio, pa auth) ──────────────────────────────

@router.api_route("/twiml/reminder/{appointment_id}", methods=["GET", "POST"])
def twiml_reminder(appointment_id: int, db: Session = Depends(get_db)):
    """Twilio e thërret këtë për TwiML — gjeneron audio shqip dhe e luan."""
    from twilio.twiml.voice_response import VoiceResponse

    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    response = VoiceResponse()

    if not appointment:
        response.say("Termini nuk u gjet.", voice="alice", language="en-GB")
        return Response(content=str(response), media_type="application/xml")

    patient = appointment.patient
    doctor = appointment.doctor

    # Gjenero audio shqip me gTTS
    audio_path = generate_reminder_audio(
        appointment_id=appointment_id,
        patient_name=patient.full_name if patient else "Pacient",
        doctor_name=doctor.full_name if doctor else "Mjeku",
        appointment_datetime=appointment.appointment_datetime,
        appointment_type=appointment.appointment_type.value,
    )

    if audio_path:
        filename = os.path.basename(audio_path)
        audio_url = f"{settings.PUBLIC_BASE_URL}/api/v1/calls/audio/{filename}"
        response.pause(length=1)
        response.play(audio_url)
        # Luaj 2 herë për t'u siguruar që pacienti e dëgjoi
        response.pause(length=1)
        response.play(audio_url)
    else:
        # Fallback me Alice nëse gTTS dështon
        response.say(
            build_reminder_text(
                patient_name=patient.full_name if patient else "Pacient",
                doctor_name=doctor.full_name if doctor else "Mjeku",
                appointment_datetime=appointment.appointment_datetime,
                appointment_type=appointment.appointment_type.value,
            ),
            voice="alice", language="en-GB"
        )

    return Response(content=str(response), media_type="application/xml")


@router.api_route("/twiml/custom", methods=["GET", "POST"])
def twiml_custom(message: str = Query(None)):
    """TwiML me mesazh të personalizuar shqip."""
    from twilio.twiml.voice_response import VoiceResponse

    response = VoiceResponse()
    if not message:
        return Response(content=str(response), media_type="application/xml")

    audio_path = generate_custom_audio(message)

    if audio_path:
        filename = os.path.basename(audio_path)
        audio_url = f"{settings.PUBLIC_BASE_URL}/api/v1/calls/audio/{filename}"
        response.pause(length=1)
        response.play(audio_url)
    else:
        response.say(message, voice="alice", language="en-GB")

    return Response(content=str(response), media_type="application/xml")


# ── API Endpoints (me auth) ───────────────────────────────────────────────────

class CustomCallRequest(BaseModel):
    phone: str
    message: str


@router.post("/test")
async def test_call(request: CustomCallRequest, _: User = Depends(get_current_user)):
    """Dërgo thirrje me mesazh të personalizuar shqip."""
    from urllib.parse import quote
    msg_encoded = quote(request.message)
    twiml_url = f"{settings.PUBLIC_BASE_URL}/api/v1/calls/twiml/custom?message={msg_encoded}"
    result = await make_call(to_phone=request.phone, twiml_url=twiml_url)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"message": "Thirrja u nis me sukses", "call_sid": result.get("call_sid")}


@router.post("/appointment/{appointment_id}")
async def call_for_appointment(
    appointment_id: int,
    phone_override: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Thirr pacientin për kujtim termini me zë shqip."""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Termini nuk u gjet")

    patient = appointment.patient
    phone = phone_override or (patient.phone if patient else None)
    if not phone:
        raise HTTPException(status_code=400, detail="Nuk ka numër telefoni")

    phone = phone.replace(" ", "")
    if not phone.startswith("+"):
        phone = "+" + phone

    # Pre-gjenero audio para thirrjes
    generate_reminder_audio(
        appointment_id=appointment.id,
        patient_name=patient.full_name if patient else "Pacient",
        doctor_name=appointment.doctor.full_name if appointment.doctor else "Mjeku",
        appointment_datetime=appointment.appointment_datetime,
        appointment_type=appointment.appointment_type.value,
    )

    twiml_url = f"{settings.PUBLIC_BASE_URL}/api/v1/calls/twiml/reminder/{appointment_id}"
    result = await make_call(to_phone=phone, twiml_url=twiml_url)

    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])

    return {
        "message": f"Thirrja u nis tek {phone}",
        "call_sid": result.get("call_sid"),
        "patient": patient.full_name if patient else phone,
    }


@router.get("/status")
def twilio_status(_: User = Depends(get_current_user)):
    client = get_twilio_client()
    if not client:
        return {
            "configured": False,
            "message": "Shto TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN dhe TWILIO_PHONE_NUMBER në .env",
        }
    return {
        "configured": True,
        "from_number": settings.TWILIO_PHONE_NUMBER,
        "public_url": settings.PUBLIC_BASE_URL,
    }
