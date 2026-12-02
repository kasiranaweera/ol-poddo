import json
import os
from typing import List, Optional
from dotenv import load_dotenv

# Load environment variables from .env file (if it exists locally)
backend_dir = os.path.dirname(os.path.dirname(__file__))
env_path = os.path.join(backend_dir, ".env")
if os.path.exists(env_path) and os.getenv("ENVIRONMENT") != "production":
    load_dotenv(env_path)

ENVIRONMENT = os.getenv("ENVIRONMENT", "development").lower()
IS_PRODUCTION = ENVIRONMENT == "production"
IS_SERVERLESS = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))


def _parse_list_env(raw_value: Optional[str], default: List[str]) -> List[str]:
    """Parse a JSON array or comma-separated list from an environment variable."""
    if not raw_value or not raw_value.strip():
        return default
    raw = raw_value.strip()
    if raw.startswith("["):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    return [item.strip() for item in raw.split(",") if item.strip()]


def normalize_database_url(url: Optional[str]) -> Optional[str]:
    """Normalize PostgreSQL URLs to use the psycopg v3 SQLAlchemy dialect."""
    if not url:
        return None
    cleaned = url.strip()
    if cleaned.startswith("postgres://"):
        cleaned = "postgresql+psycopg://" + cleaned[len("postgres://"):]
    elif cleaned.startswith("postgresql://") and "+psycopg" not in cleaned and "+psycopg2" not in cleaned:
        cleaned = "postgresql+psycopg://" + cleaned[len("postgresql://"):]
    return cleaned


def _resolve_database_url() -> Optional[str]:
    env_url = normalize_database_url(os.getenv("DATABASE_URL"))
    if env_url:
        if env_url.startswith("sqlite") and ENVIRONMENT != "test":
            raise RuntimeError(
                "SQLite is disabled outside test mode. Configure Supabase PostgreSQL in DATABASE_URL."
            )
        return env_url
    if ENVIRONMENT == "test":
        return "sqlite:///:memory:"
    return None


def _resolve_file_path(relative_or_abs: Optional[str]) -> Optional[str]:
    if not relative_or_abs:
        return None
    candidate = (
        relative_or_abs
        if os.path.isabs(relative_or_abs)
        else os.path.join(backend_dir, relative_or_abs)
    )
    return candidate if os.path.exists(candidate) else None


class Settings:
    """Application settings loaded from environment variables."""

    # App settings
    app_name: str = "OL-Poddo API"
    environment: str = ENVIRONMENT
    is_production: bool = IS_PRODUCTION
    is_serverless: bool = IS_SERVERLESS
    debug: bool = ENVIRONMENT == "development"

    # Database settings
    database_url: Optional[str] = _resolve_database_url()
    db_path: Optional[str] = database_url
    migration_database_url: Optional[str] = (
        normalize_database_url(os.getenv("MIGRATION_DATABASE_URL")) or database_url
    )
    use_null_pool: bool = (
        IS_SERVERLESS
        or os.getenv("USE_NULL_POOL", "").lower() == "true"
        or bool(database_url and ":6543" in database_url)
    )

    # Security settings
    secret_key: str = os.getenv("SECRET_KEY", "dev-only-secret-key-change-in-production")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # CORS & Trusted Hosts
    cors_origins: List[str] = _parse_list_env(
        os.getenv("CORS_ORIGINS"),
        [
            "http://localhost",
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
            "https://ol-poddo.vercel.app",
            "https://www.ol-poddo.vercel.app",
            "https://ol-poddo-backend.vercel.app",
        ],
    )
    allowed_hosts: List[str] = _parse_list_env(
        os.getenv("ALLOWED_HOSTS"),
        [
            "localhost",
            "127.0.0.1",
            "*.localhost",
            "testserver",
            "ol-poddo-backend.vercel.app",
            "*.vercel.app",
        ],
    )

    frontend_url: str = os.getenv(
        "FRONTEND_URL",
        "https://ol-poddo.vercel.app" if IS_PRODUCTION else "http://localhost:5173",
    ).rstrip("/")

    # Email settings
    smtp_server: str = os.getenv("SMTP_SERVER", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER") or os.getenv("SMTP_EMAIL", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")

    # Google Drive settings
    google_oauth_credentials_json: Optional[str] = _resolve_file_path(
        os.getenv("GOOGLE_OAUTH_CREDENTIALS_JSON")
    )
    google_service_account_json: Optional[str] = _resolve_file_path(
        os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    )
    google_service_account_info: Optional[str] = os.getenv("GOOGLE_SERVICE_ACCOUNT_INFO")

    google_drive_papers_folder_id: str = os.getenv("GOOGLE_DRIVE_PAPERS_FOLDER_ID", "")
    google_drive_textbooks_folder_id: str = os.getenv("GOOGLE_DRIVE_TEXTBOOKS_FOLDER_ID", "")
    google_drive_notes_folder_id: str = os.getenv("GOOGLE_DRIVE_NOTES_FOLDER_ID", "")

    # Google OAuth for user authentication
    google_oauth_client_id: str = os.getenv("GOOGLE_OAUTH_CLIENT_ID", "")
    google_oauth_client_secret: str = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "")
    google_oauth_redirect_uri: str = os.getenv(
        "GOOGLE_OAUTH_REDIRECT_URI",
        f"{frontend_url}/auth/google/callback",
    )

    # AI feature flags (disabled until Phase 3)
    ai_analysis_enabled: bool = os.getenv("AI_ANALYSIS_ENABLED", "false").lower() == "true"
    ai_model_version: str = os.getenv("AI_MODEL_VERSION", "")


settings = Settings()
