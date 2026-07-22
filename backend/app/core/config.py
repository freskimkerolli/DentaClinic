from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./klinika.db"
    SECRET_KEY: str = "change-this-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    ANTHROPIC_API_KEY: str = ""

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "Klinika Dentare"

    CLINIC_NAME: str = "Klinika Dentare"
    CLINIC_PHONE: str = "+383 44 000 000"
    CLINIC_ADDRESS: str = "Prishtinë, Kosovë"

    # Twilio (thirrje telefonike)
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""
    # URL publike e backend (nevojitet nga Twilio për TwiML webhook)
    # Për testim lokal përdor ngrok: https://ngrok.com
    PUBLIC_BASE_URL: str = "http://localhost:8000"

    FRONTEND_URL: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
