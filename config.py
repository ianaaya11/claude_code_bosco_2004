"""Configuration for the Bosco 2004 web app.

Reads everything from environment variables (loaded from .env). Never hardcode
secrets here.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://mizzina@localhost:5432/bttc2k4_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Image uploads (profile pictures) live under static/uploads.
    UPLOAD_FOLDER = BASE_DIR / "bosco" / "static" / "uploads"
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # Executive access code — members who register as executives must enter
    # this to receive admin credentials. Share it only with executives.
    EXECUTIVE_CODE = os.getenv("EXECUTIVE_CODE", "BOSCO-EXEC-2004")

    # Paystack
    PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY", "")
    PAYSTACK_PUBLIC_KEY = os.getenv("PAYSTACK_PUBLIC_KEY", "")
    PAYSTACK_CURRENCY = os.getenv("PAYSTACK_CURRENCY", "GHS")

    @property
    def paystack_enabled(self) -> bool:
        return bool(self.PAYSTACK_SECRET_KEY)
