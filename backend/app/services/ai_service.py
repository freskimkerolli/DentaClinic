import anthropic
from datetime import datetime, timedelta
from typing import Optional
import json
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ti je asistenti AI i {clinic_name}, një klinikë dentare moderne.
Emri yt është "DentAI" dhe je i specializuar për të ndihmuar me:
1. Caktimin e termineve dentare
2. Ndryshimin dhe anulimin e termineve
3. Informacione rreth shërbimeve dentare
4. Historikun e pacientëve
5. Disponueshmërinë e mjekëve

Konteksti aktual:
- Data dhe ora sot: {current_datetime}
- Klinika: {clinic_name}
- Telefoni i klinikës: {clinic_phone}

Gjuhët e mbështetura: Shqip (kryesore), Anglisht, Serbisht
Gjuha e paracaktuar: Shqip

Rregullat:
- Gjithmonë komunikoni miqësishëm dhe profesionalisht
- Për caktimin e termineve, mblidhni: emrin e pacientit, llojin e trajtimit, datën dhe orën e preferuar
- Konfirmoni gjithmonë detajet para finalizimit
- Nëse pacienti nuk ekziston në sistem, sugjeroni regjistrimin e tij
- Mos jepni diagnoza mjekësore - referoni tek mjeku

Disponueshmëria e mjekëve: {doctors_info}

Pacientët e regjistruar sot: {patients_context}
Terminet e sotme: {todays_appointments}
"""


def get_ai_client():
    if not settings.ANTHROPIC_API_KEY:
        return None
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


async def chat_with_ai(
    messages: list,
    doctors_info: str = "Nuk ka informacion",
    patients_context: str = "Nuk ka pacientë",
    todays_appointments: str = "Nuk ka termine sot",
) -> str:
    client = get_ai_client()
    if not client:
        return "⚠️ AI-ja nuk është konfiguruar. Ju lutemi shtoni ANTHROPIC_API_KEY në skedarin .env"

    system = SYSTEM_PROMPT.format(
        clinic_name=settings.CLINIC_NAME,
        current_datetime=datetime.now().strftime("%d/%m/%Y %H:%M"),
        clinic_phone=settings.CLINIC_PHONE,
        doctors_info=doctors_info,
        patients_context=patients_context,
        todays_appointments=todays_appointments,
    )

    try:
        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            system=system,
            messages=messages,
        )
        return response.content[0].text
    except anthropic.AuthenticationError:
        return "❌ API key i Anthropic është i pavlefshëm. Kontrolloni .env skedarin."
    except anthropic.RateLimitError:
        return "⚠️ Kufiri i kërkesave u arrit. Provoni përsëri pas pak sekondash."
    except Exception as e:
        logger.error(f"AI service error: {e}")
        return f"❌ Gabim në AI: {str(e)}"


async def parse_appointment_intent(user_message: str) -> dict:
    """Extract appointment details from natural language."""
    client = get_ai_client()
    if not client:
        return {}

    prompt = f"""Nga ky mesazh, ekstrakto informacionin e terminit dental (nëse ka):
Mesazhi: "{user_message}"

Ktheje si JSON me këto fusha (null nëse nuk përmenden):
{{
    "patient_name": null,
    "appointment_type": null,
    "preferred_date": null,
    "preferred_time": null,
    "doctor_preference": null,
    "reason": null,
    "action": "schedule|cancel|reschedule|info|other"
}}

Vetëm JSON, pa tekst shtesë."""

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        logger.error(f"Intent parsing error: {e}")
        return {"action": "other"}


async def generate_patient_summary(patient_data: dict, appointments: list, records: list) -> str:
    """Generate an AI summary of a patient's dental history."""
    client = get_ai_client()
    if not client:
        return "AI-ja nuk është e konfiguruar."

    prompt = f"""Bëj një përmbledhje të shkurtër (3-5 fjali) të historikut dental të pacientit:

Pacienti: {patient_data.get('full_name', 'N/A')}
Mosha: {patient_data.get('age', 'N/A')}
Alergji: {patient_data.get('allergies', 'Asnjë')}

Terminet e fundit ({len(appointments)}):
{chr(10).join([f"- {a.get('date', '')}: {a.get('type', '')} - {a.get('status', '')}" for a in appointments[:5]])}

Rekordet mjekësore ({len(records)}):
{chr(10).join([f"- {r.get('date', '')}: {r.get('title', '')}" for r in records[:5]])}

Shkruaj në shqip, profesionalisht."""

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
    except Exception as e:
        logger.error(f"Patient summary error: {e}")
        return "Nuk mund të gjenerohet përmbledhja."
