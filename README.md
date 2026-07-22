# 🦷 DentaClinic - Sistem Menaxhimi Klinikës Dentare

Sistem i plotë menaxhimi për klinikë dentare me integrim AI, ndërtuar me **FastAPI + React + Claude AI**.

## ✨ Veçoritë

| Veçoria | Përshkrimi |
|---------|-----------|
| 📅 **Caktim Terminesh** | Cakto, ndrysho dhe anulo termine me lehtësi |
| 🤖 **AI Asistent** | Chat me Claude AI për caktim natyral të termineve |
| 👥 **Menaxhim Pacientësh** | Regjistro dhe menaxho historikun e plotë |
| 👨‍⚕️ **Menaxhim Mjekësh** | Oraret e punës dhe disponueshmëria |
| 📧 **Njoftime Automatike** | Email 2 orë para terminit, konfirmim, anulim |
| 📋 **Historia Mjekësore** | Rekorde të plota, diagnoza, receta, kostot |
| 🔐 **Autentifikim JWT** | Siguri me role: Admin, Mjek, Recepsionist |
| 📊 **Dashboard** | Statistika dhe terminet e sotme |

## 🚀 Nisja e Shpejtë

### Kërkesat
- Python 3.11+
- Node.js 18+
- Claude API Key (Anthropic)

### 1. Klono dhe konfiguro
```bash
# Krijo .env nga shembull
cd backend
copy .env.example .env
# Edito .env dhe shto:
# ANTHROPIC_API_KEY=your-key-here
# SMTP_USERNAME dhe SMTP_PASSWORD (opsionale - për email)
```

### 2. Nis automatikisht (Windows)
```
start.bat
```

### 3. Ose nis manualisht

**Backend:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
python seed.py             # Inicializo databazën
python run.py              # Nis serverin
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### 4. Hyr në sistem
- **Frontend:** http://localhost:5173
- **API Docs:** http://localhost:8000/docs
- **Email:** admin@klinika.al
- **Fjalëkalimi:** admin123

## 🏗️ Arkitektura

```
Klinika/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── core/               # Config, Security, JWT
│   │   ├── models/             # SQLAlchemy modelet
│   │   │   ├── user.py         # Përdoruesit (Admin/Mjek/Recepsionist)
│   │   │   ├── patient.py      # Pacientët
│   │   │   ├── doctor.py       # Mjekët + oraret
│   │   │   ├── appointment.py  # Terminet
│   │   │   ├── medical_record.py # Historia mjekësore
│   │   │   └── notification.py # Log njoftimesh
│   │   ├── routers/            # API endpoints
│   │   │   ├── auth.py         # POST /login, /register
│   │   │   ├── patients.py     # CRUD pacientësh
│   │   │   ├── doctors.py      # CRUD mjekësh + disponueshmëria
│   │   │   ├── appointments.py # CRUD terminesh + statistika
│   │   │   ├── medical_records.py # CRUD rekordesh
│   │   │   └── ai_assistant.py # Claude AI chat
│   │   ├── services/
│   │   │   ├── ai_service.py        # Claude API integration
│   │   │   ├── notification_service.py # Email (SMTP)
│   │   │   └── scheduler_service.py    # APScheduler (çdo 10 min)
│   │   ├── schemas/            # Pydantic validation
│   │   ├── database.py         # SQLAlchemy setup
│   │   └── main.py             # FastAPI app + CORS
│   ├── seed.py                 # Të dhëna testimi
│   ├── run.py
│   └── requirements.txt
│
├── frontend/                   # React + TypeScript + Tailwind
│   └── src/
│       ├── pages/
│       │   ├── Dashboard.tsx   # Statistika + termine sot
│       │   ├── Patients.tsx    # Lista dhe CRUD pacientësh
│       │   ├── Appointments.tsx # Terminet me filtrim
│       │   ├── Doctors.tsx     # Kartela mjekësh
│       │   ├── History.tsx     # Historia mjekësore + AI
│       │   ├── AIAssistant.tsx # Chat interface me Claude
│       │   └── Settings.tsx    # Profili dhe cilësimet
│       ├── components/         # Komponentë të ripërdorshëm
│       └── services/           # API calls (axios)
│
├── start.bat                   # Nis gjithçka (Windows)
└── README.md
```

## 🔔 Sistemi i Njoftimeve

Scheduler ekzekutohet çdo **10 minuta** dhe kontrollon terminet brenda **2 orëve**:

1. Gjen terminet e planifikuara 1h50min - 2h10min larg
2. Dërgon email HTML me detajet e terminit
3. Shënon terminin si `reminder_sent = True`
4. Ruan log-un në tabelën `notifications`

**Llojet e email-eve:**
- ✅ Konfirmim pas caktimit
- ⏰ Kujtesë 2 orë para terminit  
- ❌ Njoftim pas anulimit
- 🔄 Konfirmim pas ndryshimit

## 🤖 AI Integration

Claude AI integrohet në dy mënyra:

1. **Chat Asistent** - Bisedë natyrale për caktim terminesh
2. **Përmbledhje Pacienti** - Gjenerim automatik i historikut mjekësor

**Modelet e përdorura:**
- `claude-opus-4-7` - Asistenti kryesor (chat)
- `claude-haiku-4-5-20251001` - Analiza e shpejta (intent, summary)

## 📡 API Endpoints

| Method | Endpoint | Përshkrimi |
|--------|----------|-----------|
| POST | `/api/v1/auth/login` | Hyrje |
| GET | `/api/v1/patients` | Lista pacientësh |
| POST | `/api/v1/appointments` | Cakto termin |
| GET | `/api/v1/appointments/today` | Terminet sot |
| DELETE | `/api/v1/appointments/{id}` | Anulo termin |
| GET | `/api/v1/doctors/{id}/availability` | Orët e lira |
| POST | `/api/v1/ai/chat` | AI Chat |
| POST | `/api/v1/ai/patient-summary` | Përmbledhje AI |

Dokumentacioni i plotë: http://localhost:8000/docs

## ⚙️ Konfigurimi i Email (Gmail)

1. Aktivizo "2-Step Verification" në Gmail
2. Shko te: Google Account → Security → App Passwords
3. Krijo App Password
4. Shto në `.env`:
```
SMTP_USERNAME=emri@gmail.com
SMTP_PASSWORD=app-password-16-karaktere
```

## 🔒 Siguria

- Fjalëkalimet hashed me **bcrypt**
- Autentifikimi me **JWT tokens**
- **CORS** i konfiguruar për frontend
- Validimi i të dhënave me **Pydantic**
- Parandalimi i **SQL Injection** (SQLAlchemy ORM)
