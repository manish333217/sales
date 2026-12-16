import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, event
from sqlalchemy.orm import declarative_base, sessionmaker

# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Read database configuration
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

# An explicit URL is useful for isolated tests and alternative deployments.
# The normal local configuration continues to use MySQL + PyMySQL.
DATABASE_URL_OVERRIDE = os.getenv("DATABASE_URL")

if DATABASE_URL_OVERRIDE:
    DATABASE_URL = DATABASE_URL_OVERRIDE
else:
    # Validate MySQL configuration before creating the production engine.
    if not all([DB_HOST, DB_USER, DB_PASSWORD, DB_NAME]):
        raise ValueError("Missing database configuration in .env file")

    DATABASE_URL = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME,
    )

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)

# SQLite is useful for isolated local tests; mirror MySQL YEAR/MONTH helpers.
if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _register_sqlite_date_helpers(connection, _record):
        from datetime import datetime as _datetime

        def _date_part(value, part):
            if value is None:
                return None
            parsed = _datetime.fromisoformat(str(value))
            return getattr(parsed, part)

        connection.create_function("year", 1, lambda value: _date_part(value, "year"))
        connection.create_function("month", 1, lambda value: _date_part(value, "month"))

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for database models
Base = declarative_base()


# Database dependency for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()