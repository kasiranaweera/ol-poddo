import sys
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

# Ensure project root is on sys.path whether invoked from repo root or backend/
backend_dir = Path(__file__).resolve().parent
project_root = backend_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from backend.core.config import settings
from backend.core.database import Base, SessionLocal, engine
from backend.core.logging import configure_logging, get_logger, request_id_ctx
from backend.models import (  # noqa: F401
    Answer,
    ForumComment,
    ForumPost,
    Grade,
    Note,
    Paper,
    PasswordResetToken,
    Question,
    Resource,
    ResourceCategory,
    ResourceComment,
    ResourceLike,
    StudyMaterial,
    StudyNote,
    Subject,
    Textbook,
    User,
    VerificationToken,
)
from backend.routes import auth, documents, files, forum, notes, questions, resources, users

configure_logging()
logger = get_logger(__name__)


def seed_initial_taxonomy() -> None:
    """Seed starter grades and subjects if the grades table is empty."""
    if SessionLocal is None:
        return

    db = SessionLocal()
    try:
        existing_grades = db.query(Grade).count()
        if existing_grades > 0:
            return

        grades_data = [
            Grade(name="Grade 6", level=6, description="Grade 6"),
            Grade(name="Grade 7", level=7, description="Grade 7"),
            Grade(name="Grade 8", level=8, description="Grade 8"),
            Grade(name="Grade 9", level=9, description="Grade 9"),
            Grade(name="Grade 10", level=10, description="Grade 10"),
            Grade(name="Grade 11 (O-Level)", level=11, description="Grade 11 (O-Level)"),
        ]
        db.add_all(grades_data)
        db.commit()

        subjects_map = {
            "Grade 11 (O-Level)": ["Mathematics", "English", "Science", "History", "Geography"],
            "Grade 10": ["Mathematics", "English", "Science", "History", "Geography"],
            "Grade 9": ["Mathematics", "English", "Science"],
        }
        for grade_name, subject_names in subjects_map.items():
            grade = db.query(Grade).filter(Grade.name == grade_name).first()
            if grade:
                for subject_name in subject_names:
                    db.add(Subject(name=subject_name, grade_id=grade.id))
        db.commit()
        logger.info("Initial grade and subject taxonomy seeded.")
    except Exception as exc:
        logger.warning("Could not initialize seed data: %s", exc)
        db.rollback()
    finally:
        db.close()


def init_dev_database() -> None:
    """Create tables only for test SQLite; PostgreSQL schema is managed by Alembic."""
    if engine is None:
        return
    try:
        if settings.database_url and settings.database_url.startswith("sqlite"):
            Base.metadata.create_all(bind=engine)
        seed_initial_taxonomy()
    except Exception as exc:
        logger.warning("Could not initialize database: %s", exc)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_dev_database()
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title="OL-Poddo API",
        description="Backend API for OL-Poddo — O/L Learning & Diagnostic Platform",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    @application.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        token = request_id_ctx.set(req_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            return response
        finally:
            request_id_ctx.reset(token)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts,
    )

    @application.get("/api/health", tags=["health"])
    def health_check():
        """Check API and database health status."""
        db_status = "unconfigured"
        if engine is not None:
            try:
                with engine.connect() as conn:
                    conn.execute(text("SELECT 1"))
                db_status = "connected"
            except Exception:
                db_status = "error"

        return {
            "status": "healthy" if db_status == "connected" else "degraded",
            "environment": settings.environment,
            "database": db_status,
            "version": "1.0.0",
            "service": "OL-Poddo API",
        }

    @application.get("/api/status", tags=["health"])
    def api_status():
        return {
            "message": "API status",
            "environment": settings.environment,
            "database_configured": settings.database_url is not None,
            "ai_analysis_enabled": settings.ai_analysis_enabled,
        }

    # Routers
    application.include_router(auth.router, prefix="/api/auth")
    application.include_router(users.router, prefix="/api/users")
    application.include_router(resources.router, prefix="/api/resources")
    application.include_router(notes.router, prefix="/api/notes")
    application.include_router(forum.router, prefix="/api/forum")
    application.include_router(questions.router, prefix="/api/questions")
    application.include_router(documents.router, prefix="/api")
    application.include_router(files.router, prefix="/api/files")

    @application.get("/", tags=["root"])
    def root():
        return {
            "message": "Welcome to OL-Poddo API",
            "description": "A comprehensive learning platform for O-Level students",
            "docs": "/api/docs",
            "version": "1.0.0",
            "endpoints": {
                "health": "/api/health",
                "auth": "/api/auth",
                "users": "/api/users",
                "resources": "/api/resources",
                "notes": "/api/notes",
                "forum": "/api/forum",
                "questions": "/api/questions",
                "documents": "/api",
                "files": "/api/files",
            },
        }

    @application.exception_handler(HTTPException)
    async def http_exception_handler(_request: Request, exc: HTTPException):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    return application


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
