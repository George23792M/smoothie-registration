"""Database engine, transactions, and shared retry primitives."""

from contextlib import contextmanager
import os
from typing import Iterator

from dotenv import load_dotenv
from psycopg2 import OperationalError as PsycopgOperationalError
from sqlalchemy import create_engine
from sqlalchemy.exc import InterfaceError, OperationalError
from sqlalchemy.orm import Session, sessionmaker
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.config.config import settings

from app.exceptions.db_exceptions import TransientDatabaseException

load_dotenv()

TRANSIENT_DATABASE_ERRORS = (
    TransientDatabaseException,
    PsycopgOperationalError,
    OperationalError,
    InterfaceError,
    TimeoutError,
    ConnectionError,
)


def transient_database_retry(operation):
    """Retry transient database operations with configured Tenacity policies."""
    return retry(
        stop=stop_after_attempt(settings.DB_RETRY_ATTEMPTS),
        wait=wait_exponential(
            multiplier=settings.DB_RETRY_MULTIPLIER,
            min=settings.DB_RETRY_MIN_SECONDS,
            max=settings.DB_RETRY_MAX_SECONDS,
        ),
        retry=retry_if_exception_type(TRANSIENT_DATABASE_ERRORS),
        reraise=True,
    )(operation)

def is_transient_database_error(error: Exception) -> bool:
    """Return whether an exception is a transient DB/network failure."""
    if isinstance(error, TRANSIENT_DATABASE_ERRORS):
        return True
    name = type(error).__name__.lower()
    return any(marker in name for marker in ("operational", "interface", "timeout", "connection"))


class DatabaseManager:
    """Create the SQLAlchemy engine and manage atomic sessions."""

    def __init__(self, app=None) -> None:
        """Initialize the database manager."""
        self.init_app()

    def init_app(self) -> None:
        """Configure the PostgreSQL engine and session factory."""
        url = self._database_url()
        pool_settings = self._pool_settings()
        self.engine = create_engine(url, **pool_settings, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    @staticmethod
    def _database_url() -> str:
        """Build the PostgreSQL URL from environment configuration."""
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        host = os.getenv("DB_HOST")
        port = os.getenv("DB_PORT")
        name = os.getenv("DB_NAME")
        return f"postgresql://{user}:{password}@{host}:{port}/{name}"

    @staticmethod
    def _pool_settings() -> dict:
        """Read validated integer pool settings from the environment."""
        return {
            "pool_size": int(os.getenv("DB_POOL_SIZE", 5)),
            "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", 10)),
            "pool_timeout": int(os.getenv("DB_POOL_TIMEOUT", 30)),
            "pool_recycle": int(os.getenv("DB_POOL_RECYCLE", 1800)),
        }

    @contextmanager
    def transaction(self) -> Iterator[Session]:
        """Yield a session and commit or roll back atomically."""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


db = DatabaseManager()



