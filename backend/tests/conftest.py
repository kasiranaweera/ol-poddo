"""Shared pytest fixtures using an isolated per-test SQLite database."""
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["ENVIRONMENT"] = "test"
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-pytest-only")

project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.core.database import Base, get_db  # noqa: E402
from backend.core.security import get_password_hash  # noqa: E402
from backend.main import create_app  # noqa: E402
from backend.models import Grade, Subject, User  # noqa: E402


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        grade10 = Grade(name="Grade 10", level=10, description="Grade 10")
        grade11 = Grade(name="Grade 11 (O-Level)", level=11, description="Grade 11")
        session.add_all([grade10, grade11])
        session.commit()
        session.refresh(grade10)
        session.refresh(grade11)

        math10 = Subject(name="Mathematics", code="MATH", grade_id=grade10.id)
        math11 = Subject(name="Mathematics", code="MATH", grade_id=grade11.id)
        session.add_all([math10, math11])
        session.commit()
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session):
    app = create_app()

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def create_user(db_session):
    def _create(
        username: str = "student1",
        email: str = "student1@example.com",
        password: str = "StrongPass1!",
        role: str = "student",
        is_verified: bool = True,
        is_active: bool = True,
        is_admin: bool = False,
    ) -> User:
        user = User(
            username=username,
            email=email,
            full_name=f"{username} Full",
            hashed_password=get_password_hash(password),
            role=role,
            is_verified=is_verified,
            is_active=is_active,
            is_admin=is_admin,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return _create


@pytest.fixture()
def auth_headers(client, create_user):
    def _headers(
        username: str = "student1",
        email: str = "student1@example.com",
        password: str = "StrongPass1!",
        role: str = "student",
        is_admin: bool = False,
    ) -> dict[str, str]:
        create_user(
            username=username,
            email=email,
            password=password,
            role=role,
            is_verified=True,
            is_active=True,
            is_admin=is_admin,
        )
        resp = client.post(
            "/api/auth/login",
            json={"username_or_email": username, "password": password},
        )
        assert resp.status_code == 200, resp.text
        token = resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _headers
