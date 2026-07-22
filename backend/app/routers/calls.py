from fastapi import APIRouter, Depends, HTTPException, Query, Response, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import os

from ..database import get_db
from ..models.appointment import Appointment
from ..models.call_session import CallSession, CallSessionStatus
from ..services.call_service import make_call, get_twilio_client
from ..services.tts_service import (
    generate_reminder_audio, generate_custom_audio, generate_audio,
    build_reminder_text, AUDIO_DIR
)
from ..services import call_ai_service
from ..core.config import settings
from .auth import get_current_user
from ..models.user import User

router = APIRouter(prefix="/calls", tags=["calls"])


def _audio_url(filename: str) -> str:
    return f"{settings.PUBLIC_BASE_URL}/api/v1/calls/audio/{filename}"


def _build_gather(call_sid: str):
    from twilio.twiml.voice_response import Gather
    return Gather(
        input="speech",
        language="sq-AL",
        speech_timeout="auto",
        action=f"{settings.PUBLIC_BASE_URL}/api/v1/calls/gather/{call_sid}",
        method="POST",
    )


def _play_or_say(verb, text: str, file_id: str):
    """Shton <Play> me audio shqip (gTTS), ose <Say> si fallback nëse gTTS dështon."""
    audio_path = generate_audio(text, file_id)
    if audio_path:
        verb.play(_audio_url(os.path.basename(audio_path)))
    else:
        verb.say(text, voice="alice", language="en-GB")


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


# ── Recepsionist AI (thirrje hyrëse) ──────────────────────────────────────────

@router.api_route("/incoming", methods=["GET", "POST"])
async def incoming_call(request: Request, db: Session = Depends(get_db)):
    """Twilio e thërret këtë kur dikush telefonon numrin e klinikës."""
    from twilio.twiml.voice_response import VoiceResponse

    form = await request.form()
    call_sid = form.get("CallSid", "")
    caller = form.get("From", "")

    session = CallSession(call_sid=call_sid, phone_number=caller)
    db.add(session)
    db.commit()

    greeting = (
        f"Përshëndetje, keni telefonuar {settings.CLINIC_NAME}. "
        "Jam asistenti automatik me zë. Si mund t'ju ndihmoj sot?"
    )

    response = VoiceResponse()
    gather = _build_gather(call_sid)
    _play_or_say(gather, greeting, f"call_{call_sid}_greet")
    response.append(gather)

    return Response(content=str(response), media_type="application/xml")


@router.api_route("/gather/{call_sid}", methods=["GET", "POST"])
async def gather_turn(call_sid: str, request: Request, db: Session = Depends(get_db)):
    """Twilio e thërret këtë pas çdo <Gather> — vazhdon bisedën me AI-në."""
    from twilio.twiml.voice_response import VoiceResponse

    form = await request.form()
    speech_result = (form.get("SpeechResult") or "").strip()

    session = db.query(CallSession).filter(CallSession.call_sid == call_sid).first()
    response = VoiceResponse()

    if not session or session.status != CallSessionStatus.in_progress:
        response.hangup()
        return Response(content=str(response), media_type="application/xml")

    if not speech_result:
        already_reprompted = any(
            t.get("content") == "__reprompt__" for t in (session.transcript or [])
        )
        if already_reprompted:
            _play_or_say(
                response,
                "Nuk arrita t'ju dëgjoj. Ju lutem telefononi sërish më vonë. Mirupafshim.",
                f"call_{call_sid}_noinput_final",
            )
            response.hangup()
            session.status = CallSessionStatus.completed
            db.commit()
            return Response(content=str(response), media_type="application/xml")

        transcript = list(session.transcript or [])
        transcript.append({"role": "system", "content": "__reprompt__"})
        session.transcript = transcript
        db.commit()

        gather = _build_gather(call_sid)
        _play_or_say(gather, "Nuk ju dëgjova, a mund të përsërisni?", f"call_{call_sid}_reprompt")
        response.append(gather)
        return Response(content=str(response), media_type="application/xml")

    result = await call_ai_service.run_call_turn(db, session, speech_result)
    reply_text = result["reply"]
    action = result["action"]
    file_id = f"call_{call_sid}_{session.turns}"

    if action == "end_call":
        _play_or_say(response, reply_text, file_id)
        response.hangup()
    elif action == "escalate":
        _play_or_say(response, reply_text, file_id)
        clinic_phone = settings.CLINIC_PHONE.replace(" ", "")
        dial = response.dial(
            timeout=20,
            caller_id=settings.TWILIO_PHONE_NUMBER,
            action=f"{settings.PUBLIC_BASE_URL}/api/v1/calls/escalate-status/{call_sid}",
        )
        dial.number(clinic_phone)
    else:
        gather = _build_gather(call_sid)
        _play_or_say(gather, reply_text, file_id)
        response.append(gather)

    return Response(content=str(response), media_type="application/xml")


@router.api_route("/escalate-status/{call_sid}", methods=["GET", "POST"])
async def escalate_status(call_sid: str, request: Request):
    """Twilio e thërret këtë pas <Dial> — luan ndjesë vetëm nëse askush nuk u përgjigj."""
    from twilio.twiml.voice_response import VoiceResponse

    form = await request.form()
    dial_status = form.get("DialCallStatus", "")

    response = VoiceResponse()
    if dial_status != "completed":
        _play_or_say(
            response,
            "Na vjen keq, askush nuk përgjigjet tani. Ju lutem telefononi sërish më vonë.",
            f"call_{call_sid}_escalate_fallback",
        )
    response.hangup()
    return Response(content=str(response), media_type="application/xml")


def _session_to_dict(session: CallSession, include_transcript: bool = False) -> dict:
    data = {
        "id": session.id,
        "call_sid": session.call_sid,
        "phone_number": session.phone_number,
        "patient_id": session.patient_id,
        "patient_name": session.patient.full_name if session.patient else None,
        "status": session.status.value if hasattr(session.status, "value") else session.status,
        "turns": session.turns,
        "created_appointment_id": session.created_appointment_id,
        "created_at": session.created_at,
    }
    if include_transcript:
        data["transcript"] = [
            t for t in (session.transcript or []) if t.get("content") != "__reprompt__"
        ]
    return data


@router.get("/sessions")
def list_call_sessions(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Lista e bisedave telefonike të fundit me AI-në (për stafin)."""
    sessions = db.query(CallSession).order_by(CallSession.created_at.desc()).limit(100).all()
    return [_session_to_dict(s) for s in sessions]


@router.get("/sessions/{session_id}")
def get_call_session(session_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Transkripti i plotë i një bisede telefonike."""
    session = db.query(CallSession).filter(CallSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Sesioni nuk u gjet")
    return _session_to_dict(session, include_transcript=True)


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
