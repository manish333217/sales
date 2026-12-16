
import os
from pathlib import Path

from dotenv import load_dotenv


# --------------------------------------------------
# PROJECT DIRECTORY
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE, override=False)


# --------------------------------------------------
# ENVIRONMENT HELPER FUNCTIONS
# --------------------------------------------------

def get_env(key: str, default: str = "") -> str:
    """Read an environment variable safely."""
    return os.getenv(key, default).strip()


def get_bool_env(key: str, default: bool = False) -> bool:
    """Convert environment variable into a boolean."""
    value = get_env(key, str(default).lower()).lower()
    return value in ("true", "1", "yes", "on")


def get_int_env(key: str, default: int) -> int:
    """Convert environment variable into an integer."""
    value = get_env(key, str(default))

    try:
        return int(value)
    except ValueError:
        raise ValueError(
            f"Environment variable {key} must be an integer."
        )


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

APP_NAME = get_env(
    "APP_NAME",
    "Sales Analytics Dashboard"
)

APP_VERSION = "1.0.0"

DEBUG = get_bool_env("DEBUG", False)


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DB_HOST = get_env("DB_HOST", "localhost")

DB_PORT = get_int_env("DB_PORT", 3306)

DB_USER = get_env("DB_USER")

DB_PASSWORD = get_env("DB_PASSWORD")

DB_NAME = get_env("DB_NAME")


# --------------------------------------------------
# API AUTHENTICATION CONFIGURATION
# --------------------------------------------------

APP_API_KEY = get_env("APP_API_KEY")


# --------------------------------------------------
# VALIDATE DATABASE CONFIGURATION
# --------------------------------------------------

def validate_database_config() -> None:
    """Check whether mandatory database settings exist."""

    missing = []

    if not DB_HOST:
        missing.append("DB_HOST")

    if not DB_USER:
        missing.append("DB_USER")

    if not DB_PASSWORD:
        missing.append("DB_PASSWORD")

    if not DB_NAME:
        missing.append("DB_NAME")

    if missing:
        raise ValueError(
            "Missing database configuration: "
            + ", ".join(missing)
        )


# --------------------------------------------------
# SETTINGS CLASS
# --------------------------------------------------

class Settings:
    """Central application settings."""

    app_name = APP_NAME
    app_version = APP_VERSION
    debug = DEBUG

    db_host = DB_HOST
    db_port = DB_PORT
    db_user = DB_USER
    db_password = DB_PASSWORD
    db_name = DB_NAME

    app_api_key = APP_API_KEY


settings = Settings()
