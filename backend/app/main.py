from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from .core.config import settings
from .database import engine, Base
from .models import User, Patient, Doctor, Appointment, MedicalRecord, Notification, CallSession
from .routers import auth, patients, doctors, appointments, medical_records, ai_assistant, calls
from .services.scheduler_service import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title=f"{settings.CLINIC_NAME} - Sistem Menaxhimi",
    description="Sistem i plotë menaxhimi për klinikë dentare me AI",
    version="1.0.0",
    lifespan=lifespan,
    redirect_slashes=True,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(patients.router, prefix="/api/v1")
app.include_router(doctors.router, prefix="/api/v1")
app.include_router(appointments.router, prefix="/api/v1")
app.include_router(medical_records.router, prefix="/api/v1")
app.include_router(ai_assistant.router, prefix="/api/v1")
app.include_router(calls.router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "message": f"Mirë se vini në {settings.CLINIC_NAME} API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "ok", "clinic": settings.CLINIC_NAME}
