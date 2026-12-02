"""Document validation, serialization, and permission helpers."""
from typing import Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ..models.document import Medium, Paper, PaperType, StudyNote, Textbook
from ..models.grade import Grade, Subject
from ..models.user import User

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx", "txt"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


def validate_upload_metadata(file: UploadFile) -> str:
    """Validate uploaded filename extension and declared MIME type."""
    filename = file.filename or ""
    file_ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type '.{file_ext}' not allowed. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"MIME type '{file.content_type}' not allowed",
        )
    return file_ext


async def read_and_validate_upload(file: UploadFile) -> bytes:
    """Read uploaded file bytes once and validate size and basic magic header."""
    file_ext = validate_upload_metadata(file)
    content = await file.read()
    file_size = len(content)

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {MAX_FILE_SIZE // (1024 * 1024)}MB",
        )
    if file_ext == "pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file signature",
        )
    return content


def parse_medium(medium: str) -> Medium:
    try:
        return Medium(medium.lower())
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid medium '{medium}'. Allowed: {[m.value for m in Medium]}",
        ) from exc


def parse_paper_type(paper_type: str) -> PaperType:
    try:
        return PaperType(paper_type.lower())
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid paper_type '{paper_type}'. Allowed: {[pt.value for pt in PaperType]}",
        ) from exc


def verify_grade_and_subject(db: Session, grade_id: int, subject_id: int) -> tuple[Grade, Subject]:
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grade not found")

    subject = (
        db.query(Subject)
        .filter(Subject.id == subject_id, Subject.grade_id == grade_id)
        .first()
    )
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found for this grade",
        )
    return grade, subject


def is_admin_or_manager(user: Optional[User]) -> bool:
    if not user:
        return False
    return bool(user.is_admin or getattr(user, "role", "student") in ("admin", "content_manager"))


def ensure_can_view(doc: Paper | Textbook | StudyNote, current_user: Optional[User]) -> None:
    if doc.is_public:
        return
    if current_user and (
        getattr(doc, "owner_id", None) == current_user.id or is_admin_or_manager(current_user)
    ):
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to view this document",
    )


def ensure_can_delete(doc: Paper | Textbook | StudyNote, current_user: User) -> None:
    owner_id = getattr(doc, "owner_id", None)
    if is_admin_or_manager(current_user):
        return
    if owner_id is not None and owner_id == current_user.id:
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Not authorized to delete this document",
    )


def serialize_document(doc: Paper | Textbook | StudyNote) -> dict:
    """Build enriched document payload with grade/subject names and Drive endpoints."""
    file_id = doc.google_drive_id
    data = {
        "id": doc.id,
        "title": doc.title,
        "description": doc.description,
        "medium": doc.medium.value if isinstance(doc.medium, Medium) else doc.medium,
        "grade_id": doc.grade_id,
        "subject_id": doc.subject_id,
        "grade_name": doc.grade.name if getattr(doc, "grade", None) else None,
        "subject_name": doc.subject.name if getattr(doc, "subject", None) else None,
        "owner_id": getattr(doc, "owner_id", None),
        "google_drive_id": file_id,
        "google_drive_url": doc.google_drive_url,
        "download_url": f"/api/files/download/{file_id}",
        "preview_url": f"/api/files/preview/{file_id}",
        "thumbnail_url": f"/api/files/thumbnail/{file_id}",
        "is_public": doc.is_public,
        "created_at": doc.created_at,
        "updated_at": doc.updated_at,
    }
    if isinstance(doc, Paper):
        data["paper_type"] = (
            doc.paper_type.value if isinstance(doc.paper_type, PaperType) else doc.paper_type
        )
        data["exam_year"] = doc.exam_year
    elif isinstance(doc, Textbook):
        data["part"] = doc.part
    elif isinstance(doc, StudyNote):
        data["lesson"] = doc.lesson
    return data
