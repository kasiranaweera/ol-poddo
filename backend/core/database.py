from fastapi import HTTPException, status
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool

from .config import settings
from .logging import get_logger

logger = get_logger(__name__)


def build_engine(database_url: str | None):
    """Create a SQLAlchemy engine configured for SQLite or Supabase PostgreSQL."""
    if not database_url:
        return None

    kwargs: dict = {"echo": False}

    if database_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    else:
        connect_args: dict = {}
        is_local = "localhost" in database_url or "127.0.0.1" in database_url
        if not is_local and "sslmode=" not in database_url:
            connect_args["sslmode"] = "require"

        if settings.use_null_pool:
            kwargs["poolclass"] = NullPool
            # Disable psycopg3 prepared statements for Supabase transaction pooling (port 6543)
            if "+psycopg" in database_url:
                connect_args["prepare_threshold"] = None
        else:
            kwargs["pool_pre_ping"] = True
            kwargs["pool_size"] = 5
            kwargs["max_overflow"] = 10

        if connect_args:
            kwargs["connect_args"] = connect_args

    return create_engine(database_url, **kwargs)


engine = None
SessionLocal = None

if settings.database_url:
    try:
        engine = build_engine(settings.database_url)
        with engine.connect():
            pass
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        scheme = settings.database_url.split("://", 1)[0]
        logger.info("Database engine initialized (dialect=%s, null_pool=%s)", scheme, settings.use_null_pool)
    except Exception as exc:
        logger.warning("Could not initialize database engine: %s", exc)
        engine = None
        SessionLocal = None
else:
    logger.warning("DATABASE_URL is not configured; database-backed endpoints will return 503.")

Base = declarative_base()


def get_db():
    """Dependency to provide a scoped SQLAlchemy session."""
    if SessionLocal is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured.",
        )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
