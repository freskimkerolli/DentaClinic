import anthropic
from datetime import datetime, date as date_type
from sqlalchemy.orm import Session
import json
import logging

from ..core.config import settings
from ..models.doctor import Doctor
from ..models.patient import Patient
from ..models.appointment import AppointmentType
from ..models.call_session import CallSession
from . import appointment_service, patient_service

logger = logging.getLogger(__name__)

MAX_TURNS = 8
MAX_TOOL_ROUNDTRIPS = 5

APPOINTMENT_TYPE_VALUES = [t.value for t in AppointmentType]

SYSTEM_PROMPT_CALL = """Ti je "DentAI", asistenti zanor i {clinic_name}, duke folur direkt në telefon me një klient.

Rregulla të rrepta për bisedën zanore:
- Përgjigjju SHKURT (1-2 fjali), sepse teksti yt lexohet me zë me te.
- Pyet VETËM një gjë në një kohë (mos kombino disa pyetje në një fjali).
- Në fillim të bisedës thuaj shkurt që je asistent automatik.
- Para se të caktosh terminin përfundimtar, përsërit me zë datën, orën dhe mjekun për konfirmim.
- Për të caktuar termin duhet: emri i plotë i klientit, mjeku, data, ora, dhe lloji i shërbimit.
- Llojet e shërbimit të lejuara: {appointment_types}
- Përdor check_availability për të parë orët e lira përpara se të propozosh një orë.
- Përdor book_appointment VETËM pasi klienti ta ketë konfirmuar termini.
- Nëse klienti kërkon diçka që s'ka lidhje me caktimin e termineve të reja (urgjencë, ankesë,
  anulim ose ndryshim termini ekzistues, pyetje komplekse mjekësore), përdor escalate_to_human.
- Kur biseda të përfundojë (termini u caktua, ose klienti thotë mirupafshim/faleminderit),
  përdor end_call me një mesazh të shkurtër lamtumire.

Konteksti:
- Data dhe ora tani: {current_datetime}
- Telefoni i klientit që po thërret: {caller_phone}
- Pacienti në sistem: {patient_context}
- Mjekët e disponueshëm (përdor ID-në për tools, mos e thuaj me zë): {doctors_info}
"""

TOOLS = [
    {
        "name": "check_availability",
        "description": "Kontrollo orët e lira të një mjeku për një datë të caktuar.",
        "input_schema": {
            "type": "object",
            "properties": {
                "doctor_id": {"type": "integer", "description": "ID e mjekut"},
                "date": {"type": "string", "description": "Data në format YYYY-MM-DD"},
            },
            "required": ["doctor_id", "date"],
        },
    },
    {
        "name": "book_appointment",
        "description": "Cakto një termin të ri për klientin që po telefonon. Krijon pacientin nëse nuk ekziston.",
        "input_schema": {
            "type": "object",
            "properties": {
                "doctor_id": {"type": "integer"},
                "date": {"type": "string", "description": "YYYY-MM-DD"},
                "time": {"type": "string", "description": "HH:MM (24 orë)"},
                "appointment_type": {"type": "string", "enum": APPOINTMENT_TYPE_VALUES},
                "patient_first_name": {"type": "string"},
                "patient_last_name": {"type": "string"},
                "reason": {"type": "string"},
            },
            "required": [
                "doctor_id", "date", "time", "appointment_type",
                "patient_first_name", "patient_last_name",
            ],
        },
    },
    {
        "name": "escalate_to_human",
        "description": "Transfero thirrjen tek një njeri në klinikë kur kërkesa nuk mund të trajtohet automatikisht.",
        "input_schema": {
            "type": "object",
            "properties": {"reason": {"type": "string"}},
            "required": ["reason"],
        },
    },
    {
        "name": "end_call",
        "description": "Përfundo thirrjen kur biseda ka mbaruar (termini u caktua ose klienti u përshëndet).",
        "input_schema": {
            "type": "object",
            "properties": {"farewell_message": {"type": "string"}},
            "required": ["farewell_message"],
        },
    },
]


def get_ai_client():
    if not settings.ANTHROPIC_API_KEY:
        return None
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _build_doctors_info(db: Session) -> str:
    doctors = db.query(Doctor).filter(Doctor.is_active == True).all()
    if not doctors:
        return "Nuk ka mjekë të regjistruar"
    return "\n".join(f"- ID {d.id}: {d.full_name} ({d.specialization})" for d in doctors)


def _execute_tool(db: Session, call_session: CallSession, tool_name: str, tool_input: dict) -> dict:
    """Ekzekuton një tool dhe kthen rezultatin (do t'i kthehet Claude-it si tool_result)."""
    if tool_name == "check_availability":
        try:
            check_date = date_type.fromisoformat(tool_input["date"])
            return appointment_service.get_availability(db, tool_input["doctor_id"], check_date)
        except (ValueError, KeyError) as e:
            return {"error": str(e)}

    if tool_name == "book_appointment":
        try:
            appointment_datetime = datetime.strptime(
                f"{tool_input['date']} {tool_input['time']}", "%Y-%m-%d %H:%M"
            )
            patient = patient_service.find_or_create_patient(
                db,
                phone=call_session.phone_number,
                first_name=tool_input["patient_first_name"],
                last_name=tool_input["patient_last_name"],
            )
            appointment = appointment_service.create_appointment_record(
                db,
                patient_id=patient.id,
                doctor_id=tool_input["doctor_id"],
                appointment_datetime=appointment_datetime,
                appointment_type=tool_input["appointment_type"],
                reason=tool_input.get("reason"),
            )
            call_session.patient_id = patient.id
            call_session.created_appointment_id = appointment.id
            db.commit()
            return {"success": True, "appointment_id": appointment.id}
        except (ValueError, KeyError) as e:
            return {"success": False, "error": str(e)}

    if tool_name in ("escalate_to_human", "end_call"):
        return {"acknowledged": True}

    return {"error": f"Tool i panjohur: {tool_name}"}


async def run_call_turn(db: Session, call_session: CallSession, user_speech: str) -> dict:
    """Përpunon një radhë të bisedës. Kthen {"reply": str, "action": "continue"|"end_call"|"escalate"}."""
    client = get_ai_client()
    if not client:
        return {"reply": "Na vjen keq, asistenti AI nuk është konfiguruar.", "action": "end_call"}

    transcript = list(call_session.transcript or [])
    transcript.append({"role": "user", "content": user_speech})

    call_session.turns = (call_session.turns or 0) + 1
    if call_session.turns > MAX_TURNS:
        farewell = (
            "Na vjen keq, po e mbyll thirrjen. Ju lutem telefononi sërish ose vizitoni "
            "klinikën për të përfunduar caktimin e terminit."
        )
        transcript.append({"role": "assistant", "content": farewell})
        call_session.transcript = transcript
        db.commit()
        return {"reply": farewell, "action": "end_call"}

    existing_patient = db.query(Patient).filter(Patient.phone == call_session.phone_number).first()
    patient_context = (
        f"{existing_patient.full_name}, ka qenë pacient më parë"
        if existing_patient else "Klient i ri, nuk ekziston në sistem"
    )

    system = SYSTEM_PROMPT_CALL.format(
        clinic_name=settings.CLINIC_NAME,
        current_datetime=datetime.now().strftime("%d/%m/%Y %H:%M"),
        caller_phone=call_session.phone_number,
        patient_context=patient_context,
        doctors_info=_build_doctors_info(db),
        appointment_types=", ".join(f'"{v}"' for v in APPOINTMENT_TYPE_VALUES),
    )

    messages = [{"role": t["role"], "content": t["content"]} for t in transcript]

    action = "continue"
    reply_text = ""

    try:
        for _ in range(MAX_TOOL_ROUNDTRIPS):
            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=500,
                system=system,
                tools=TOOLS,
                messages=messages,
            )

            tool_uses = [b for b in response.content if b.type == "tool_use"]
            text_blocks = [b.text for b in response.content if b.type == "text"]
            if text_blocks:
                reply_text = " ".join(text_blocks).strip()

            if not tool_uses:
                break

            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for tool_use in tool_uses:
                outcome = _execute_tool(db, call_session, tool_use.name, tool_use.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(outcome, ensure_ascii=False),
                })
                if tool_use.name == "escalate_to_human":
                    action = "escalate"
                    if not reply_text:
                        reply_text = "Po ju kaloj tek një koleg në klinikë, një moment ju lutem."
                elif tool_use.name == "end_call":
                    action = "end_call"
                    if not reply_text:
                        reply_text = tool_use.input.get("farewell_message", "Faleminderit, mirupafshim.")

            messages.append({"role": "user", "content": tool_results})

            if action in ("escalate", "end_call"):
                break
    except Exception as e:
        logger.error(f"Call AI error: {e}")
        reply_text = reply_text or "Na vjen keq, pati një gabim teknik. Ju lutem telefononi sërish."
        action = "end_call"

    if not reply_text:
        reply_text = "Faleminderit."

    transcript.append({"role": "assistant", "content": reply_text})
    call_session.transcript = transcript
    if action == "end_call":
        call_session.status = "completed"
    elif action == "escalate":
        call_session.status = "escalated"
    db.commit()

    return {"reply": reply_text, "action": action}
