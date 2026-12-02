import importlib.util
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SQLITE_URL = f"sqlite:///{os.path.join(BACKEND_DIR, 'sign_language.db')}"


def _normalize_database_url(url: str) -> str:
    """Ensure postgresql:// uses psycopg2 when psycopg (v3) is not installed."""
    if url.startswith("postgresql://"):
        has_psycopg3 = importlib.util.find_spec("psycopg") is not None
        has_psycopg2 = importlib.util.find_spec("psycopg2") is not None
        if not has_psycopg3 and has_psycopg2:
            return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


def _build_engine():
    db_url = _normalize_database_url(settings.DATABASE_URL)

    if db_url.startswith("sqlite"):
        return create_engine(db_url, connect_args={"check_same_thread": False})

    candidate_engine = create_engine(db_url, pool_pre_ping=True)
    if settings.REQUIRE_POSTGRES:
        return candidate_engine

    try:
        with candidate_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return candidate_engine
    except Exception as exc:
        print(
            f"[database] PostgreSQL unavailable ({exc}); "
            f"falling back to local SQLite at {DEFAULT_SQLITE_URL}"
        )
        candidate_engine.dispose()
        return create_engine(
            DEFAULT_SQLITE_URL,
            connect_args={"check_same_thread": False},
        )


engine = _build_engine()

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
