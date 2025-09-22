"""Database connection management for LibreMonitor."""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from libremonitor.config import get_settings


_engine: Engine | None = None
_SessionLocal: sessionmaker | None = None


def get_engine() -> Engine:
    """Get SQLAlchemy engine with connection pooling."""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            settings.database.connection_string,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
        )
    return _engine


def _get_session_factory() -> sessionmaker:
    """Get session factory."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            bind=get_engine(),
            autocommit=False,
            autoflush=False,
        )
    return _SessionLocal


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Get database session context manager."""
    SessionLocal = _get_session_factory()
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db() -> None:
    """Initialize database schema and TimescaleDB hypertables."""
    from libremonitor.models import Base
    Base.metadata.create_all(bind=get_engine())


class DatabaseSession:
    """Database session context manager class."""

    def __init__(self) -> None:
        self._session: Session | None = None

    def __enter__(self) -> Session:
        SessionLocal = _get_session_factory()
        self._session = SessionLocal()
        return self._session

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._session is not None:
            if exc_type is not None:
                self._session.rollback()
            else:
                self._session.commit()
            self._session.close()
