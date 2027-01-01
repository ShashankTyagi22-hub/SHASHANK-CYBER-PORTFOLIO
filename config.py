import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Create instance directory
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)


class Config:

    # Flask security
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "development-only-change-this-secret"
    )

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(INSTANCE_DIR / 'portfolio.db').as_posix()}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload configuration
    UPLOAD_FOLDER = str(
        BASE_DIR / "static" / "uploads"
    )

    MAX_CONTENT_LENGTH = 25 * 1024 * 1024

    ALLOWED_IMAGE_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg",
        "webp"
    }

    ALLOWED_DOCUMENT_EXTENSIONS = {
        "pdf"
    }

    # Admin credentials
    ADMIN_EMAIL = os.getenv(
        "ADMIN_EMAIL",
        ""
    )

    ADMIN_PASSWORD_HASH = os.getenv(
        "ADMIN_PASSWORD_HASH",
        ""
    )

    # Gmail SMTP configuration
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 465
    MAIL_USE_SSL = True

    MAIL_USERNAME = os.getenv(
        "MAIL_USERNAME",
        ""
    )

    MAIL_APP_PASSWORD = os.getenv(
        "MAIL_APP_PASSWORD",
        ""
    )

    # AI chatbot configuration
    AI_API_KEY = os.getenv(
        "AI_API_KEY",
        ""
    )

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Enable HTTPS-only cookies in production
    SESSION_COOKIE_SECURE = (
        os.getenv("FLASK_ENV") == "production"
    )