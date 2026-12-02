"""Health, entrypoint, and Alembic migration smoke tests."""
import subprocess
import sys
from pathlib import Path


def test_root_and_status(client):
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.json()["version"] == "1.0.0"

    status_resp = client.get("/api/status")
    assert status_resp.status_code == 200
    assert "ai_analysis_enabled" in status_resp.json()

    health_resp = client.get("/api/health")
    assert health_resp.status_code == 200
    assert "X-Request-ID" in health_resp.headers


def test_vercel_entrypoint_exports_app():
    from backend.api.index import app as vercel_app

    assert vercel_app is not None
    route_paths = {route.path for route in vercel_app.routes}
    assert "/api/health" in route_paths
    assert "/api/auth/login" in route_paths
    assert "/api/files/download/{file_id}" in route_paths


def test_alembic_upgrade_on_fresh_sqlite(tmp_path):
    db_file = tmp_path / "alembic_fresh.db"
    backend_dir = Path(__file__).resolve().parent.parent
    alembic_exe = Path(sys.executable).parent / "alembic"
    env = {
        "PATH": str(Path(sys.executable).parent),
        "ENVIRONMENT": "test",
        "DATABASE_URL": f"sqlite:///{db_file}",
        "MIGRATION_DATABASE_URL": f"sqlite:///{db_file}",
    }
    result = subprocess.run(
        [str(alembic_exe), "upgrade", "head"],
        cwd=str(backend_dir),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert db_file.exists()


def test_supabase_pooler_url_normalization_and_null_pool(monkeypatch):
    from sqlalchemy.pool import NullPool

    from backend.core.config import normalize_database_url, settings
    from backend.core.database import build_engine

    raw_tx_url = (
        "postgresql://postgres.hhpzvpaxahtlpromiiwi:pass@aws-1-ap-southeast-2.pooler.supabase.com:6543/postgres"
    )
    normalized = normalize_database_url(raw_tx_url)
    assert normalized.startswith("postgresql+psycopg://")

    monkeypatch.setattr(settings, "use_null_pool", True)
    engine = build_engine(normalized)
    try:
        assert isinstance(engine.pool, NullPool)
    finally:
        engine.dispose()


def test_sqlite_rejected_outside_test_environment(monkeypatch):
    import pytest
    from backend.core import config

    monkeypatch.setattr(config, "ENVIRONMENT", "development")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///ol_poddo.db")
    with pytest.raises(RuntimeError, match="SQLite is disabled"):
        config._resolve_database_url()


