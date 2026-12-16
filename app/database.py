
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, event
from sqlalchemy.orm import declarative_base, sessionmaker

# Load local .env when available.
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Support both local DB_* and Railway MYSQL* variables.
DB_HOST = os.getenv("DB_HOST") or os.getenv("MYSQLHOST")
DB_PORT = (
    os.getenv("DB_PORT")
    or os.getenv("MYSQLPORT")
    or "3306"
)
DB_USER = os.getenv("DB_USER") or os.getenv("MYSQLUSER")
DB_PASSWORD = os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD")
DB_NAME = (
    os.getenv("DB_NAME")
    or os.getenv("MYSQLDATABASE")
    or os.getenv("MYSQL_DATABASE")
)

# Optional explicit database URL.
DATABASE_URL_OVERRIDE = os.getenv("DATABASE_URL")

if DATABASE_URL_OVERRIDE:
    DATABASE_URL = DATABASE_URL_OVERRIDE
else:
    missing = [
        name for name, value in {
            "DB_HOST / MYSQLHOST": DB_HOST,
            "DB_USER / MYSQLUSER": DB_USER,
            "DB_PASSWORD / MYSQLPASSWORD": DB_PASSWORD,
            "DB_NAME / MYSQLDATABASE": DB_NAME,
        }.items()
        if not value
    ]

    if missing:
        raise ValueError(
            "Missing database environment variables: "
            + ", ".join(missing)
        )

    DATABASE_URL = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME,
    )

# Create SQLAlchemy engine.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)

# SQLite helpers for isolated tests.
if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _register_sqlite_date_helpers(connection, _record):
        from datetime import datetime

        def date_part(value, part):
            if value is None:
                return None
            parsed = datetime.fromisoformat(str(value))
            return getattr(parsed, part)

        connection.create_function(
            "year", 1,
            lambda value: date_part(value, "year")
        )
        connection.create_function(
            "month", 1,
            lambda value: date_part(value, "month")
        )

# Create database sessions.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
