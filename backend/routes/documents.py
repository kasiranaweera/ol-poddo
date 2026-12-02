"""Document Routes — Grades, Subjects, Papers, Textbooks, and Study Notes."""
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from ..core.config import settings
from ..core.database import get_db
from ..core.google_drive import GoogleDriveManager
from ..core.logging import get_logger
from ..core.rate_limit import upload_rate_limiter
from ..core.security import get_current_user, get_optional_current_user, require_content_manager
from ..models.document import Medium, Paper, StudyNote, Textbook
from ..models.grade import Grade, Subject
from ..models.user import User
from ..schemas.document import (
    GoogleDriveUploadResponse,
    GradeCreate,
    GradeResponse,
    PaperListResponse,
    PaperResponse,
    StudyNoteListResponse,
    StudyNoteResponse,
    SubjectCreate,
    SubjectResponse,
    TextbookListResponse,
    TextbookResponse,
)
from ..services.document_service import (
    ensure_can_delete,
    ensure_can_view,
    parse_medium,
    parse_paper_type,
    read_and_validate_upload,
    serialize_document,
    verify_grade_and_subject,
)

logger = get_logger(__name__)
router = APIRouter(tags=["documents"])


def _utcnow_ts() -> float:
    return datetime.now(timezone.utc).timestamp()


def _clean_folder_id(folder_id: Optional[str]) -> Optional[str]:
    return folder_id.strip() if folder_id and folder_id.strip() else None


def _require_verified_user(current_user: User) -> None:
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before uploading materials",
        )


# ==================== Grade & Subject Routes ====================


@router.get("/grades", response_model=List[GradeResponse])
async def get_all_grades(db: Session = Depends(get_db)):
    """Get all grades ordered by level."""
    return db.query(Grade).order_by(Grade.level).all()


@router.get("/grades/{grade_id}", response_model=GradeResponse)
async def get_grade(grade_id: int, db: Session = Depends(get_db)):
    """Get specific grade."""
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grade not found")
    return grade


@router.get("/grades/{grade_id}/subjects", response_model=List[SubjectResponse])
async def get_grade_subjects(grade_id: int, db: Session = Depends(get_db)):
    """Get subjects for a specific grade."""
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grade not found")
    return db.query(Subject).filter(Subject.grade_id == grade_id).order_by(Subject.name).all()


@router.post("/grades", response_model=GradeResponse, status_code=status.HTTP_201_CREATED)
async def create_grade(
    grade_data: GradeCreate,
    current_user: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    """Create a new grade (admin or content_manager only)."""
    existing_grade = db.query(Grade).filter(Grade.name == grade_data.name).first()
    if existing_grade:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Grade '{grade_data.name}' already exists",
        )

    new_grade = Grade(
        name=grade_data.name,
        level=grade_data.level,
        description=grade_data.description,
    )
    db.add(new_grade)
    db.commit()
    db.refresh(new_grade)
    logger.info("Grade '%s' created by user=%s", new_grade.name, current_user.username)
    return new_grade


@router.post("/subjects", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
async def create_subject(
    subject_data: SubjectCreate,
    current_user: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    """Create a new subject for a grade (admin or content_manager only)."""
    grade = db.query(Grade).filter(Grade.id == subject_data.grade_id).first()
    if not grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Grade with id {subject_data.grade_id} not found",
        )

    existing_subject = (
        db.query(Subject)
        .filter(Subject.grade_id == subject_data.grade_id, Subject.name == subject_data.name)
        .first()
    )
    if existing_subject:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Subject '{subject_data.name}' already exists for {grade.name}",
        )

    new_subject = Subject(
        grade_id=subject_data.grade_id,
        name=subject_data.name,
        code=subject_data.code,
        description=subject_data.description,
    )
    db.add(new_subject)
    db.commit()
    db.refresh(new_subject)
    logger.info("Subject '%s' created by user=%s", new_subject.name, current_user.username)
    return new_subject


# ==================== Paper Routes ====================


@router.post(
    "/papers/upload",
    response_model=GoogleDriveUploadResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(upload_rate_limiter)],
)
async def upload_paper(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    grade_id: int = Form(...),
    subject_id: int = Form(...),
    paper_type: str = Form(default="other"),
    medium: str = Form(default="english"),
    exam_year: Optional[int] = Form(None),
    is_public: bool = Form(default=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a new paper to Google Drive and store metadata."""
    _require_verified_user(current_user)
    file_bytes = await read_and_validate_upload(file)
    grade, subject = verify_grade_and_subject(db, grade_id, subject_id)
    paper_type_enum = parse_paper_type(paper_type)
    medium_enum = parse_medium(medium)

    drive_manager = GoogleDriveManager()
    filename = f"Paper_{grade.id}_{subject.id}_{_utcnow_ts()}_{file.filename}"
    folder_id = _clean_folder_id(settings.google_drive_papers_folder_id)

    file_id, shareable_link = drive_manager.upload_file_from_bytes(
        file_bytes=file_bytes,
        filename=filename,
        mime_type=file.content_type or "application/pdf",
        folder_id=folder_id,
        description=description,
    )

    db_paper = Paper(
        owner_id=current_user.id,
        grade_id=grade_id,
        subject_id=subject_id,
        title=title.strip(),
        description=description,
        paper_type=paper_type_enum,
        medium=medium_enum,
        exam_year=exam_year,
        google_drive_id=file_id,
        google_drive_url=shareable_link,
        is_public=is_public,
    )
    db.add(db_paper)
    db.commit()
    db.refresh(db_paper)

    return GoogleDriveUploadResponse(
        id=db_paper.id,
        file_id=file_id,
        filename=file.filename or filename,
        google_drive_url=shareable_link,
        download_url=f"/api/files/download/{file_id}",
        preview_url=f"/api/files/preview/{file_id}",
        message="Paper uploaded successfully!",
    )


@router.get("/papers/my", response_model=List[PaperListResponse])
async def get_user_papers(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get papers uploaded by current user."""
    papers = (
        db.query(Paper)
        .options(joinedload(Paper.grade), joinedload(Paper.subject))
        .filter(Paper.owner_id == current_user.id)
        .order_by(Paper.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [serialize_document(p) for p in papers]


@router.get("/papers", response_model=List[PaperListResponse])
async def get_papers(
    grade_id: Optional[int] = None,
    subject_id: Optional[int] = None,
    paper_type: Optional[str] = None,
    medium: Optional[str] = None,
    exam_year: Optional[int] = None,
    q: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get public papers with filtering and pagination."""
    query = (
        db.query(Paper)
        .options(joinedload(Paper.grade), joinedload(Paper.subject))
        .filter(Paper.is_public == True)
    )
    if grade_id:
        query = query.filter(Paper.grade_id == grade_id)
    if subject_id:
        query = query.filter(Paper.subject_id == subject_id)
    if paper_type:
        query = query.filter(Paper.paper_type == parse_paper_type(paper_type))
    if medium:
        query = query.filter(Paper.medium == parse_medium(medium))
    if exam_year:
        query = query.filter(Paper.exam_year == exam_year)
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        query = query.filter(or_(Paper.title.ilike(pattern), Paper.description.ilike(pattern)))

    papers = query.order_by(Paper.created_at.desc()).offset(skip).limit(limit).all()
    return [serialize_document(p) for p in papers]


@router.get("/papers/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """Get specific paper (public or owned by current user)."""
    paper = (
        db.query(Paper)
        .options(joinedload(Paper.grade), joinedload(Paper.subject))
        .filter(Paper.id == paper_id)
        .first()
    )
    if not paper:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paper not found")
    ensure_can_view(paper, current_user)
    return serialize_document(paper)


@router.delete("/papers/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_paper(
    paper_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a paper (owner or admin/content_manager)."""
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paper not found")
    ensure_can_delete(paper, current_user)

    try:
        GoogleDriveManager().delete_file(paper.google_drive_id)
    except Exception as exc:
        logger.warning("Failed to delete paper file from Google Drive: %s", exc)

    db.delete(paper)
    db.commit()
    return None


# ==================== Textbook Routes ====================


@router.post(
    "/textbooks/upload",
    response_model=GoogleDriveUploadResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(upload_rate_limiter)],
)
async def upload_textbook(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    grade_id: int = Form(...),
    subject_id: int = Form(...),
    medium: str = Form(default="english"),
    part: Optional[str] = Form(None),
    is_public: bool = Form(default=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a new textbook to Google Drive and store metadata."""
    _require_verified_user(current_user)
    file_bytes = await read_and_validate_upload(file)
    grade, subject = verify_grade_and_subject(db, grade_id, subject_id)
    medium_enum = parse_medium(medium)

    drive_manager = GoogleDriveManager()
    filename = f"Textbook_{grade.id}_{subject.id}_{_utcnow_ts()}_{file.filename}"
    folder_id = _clean_folder_id(settings.google_drive_textbooks_folder_id)

    file_id, shareable_link = drive_manager.upload_file_from_bytes(
        file_bytes=file_bytes,
        filename=filename,
        mime_type=file.content_type or "application/pdf",
        folder_id=folder_id,
        description=description,
    )

    db_textbook = Textbook(
        owner_id=current_user.id,
        grade_id=grade_id,
        subject_id=subject_id,
        title=title.strip(),
        description=description,
        medium=medium_enum,
        part=part,
        google_drive_id=file_id,
        google_drive_url=shareable_link,
        is_public=is_public,
    )
    db.add(db_textbook)
    db.commit()
    db.refresh(db_textbook)

    return GoogleDriveUploadResponse(
        id=db_textbook.id,
        file_id=file_id,
        filename=file.filename or filename,
        google_drive_url=shareable_link,
        download_url=f"/api/files/download/{file_id}",
        preview_url=f"/api/files/preview/{file_id}",
        message="Textbook uploaded successfully!",
    )


@router.get("/textbooks/my", response_model=List[TextbookListResponse])
async def get_user_textbooks(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get textbooks uploaded by current user."""
    textbooks = (
        db.query(Textbook)
        .options(joinedload(Textbook.grade), joinedload(Textbook.subject))
        .filter(Textbook.owner_id == current_user.id)
        .order_by(Textbook.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [serialize_document(t) for t in textbooks]


@router.get("/textbooks", response_model=List[TextbookListResponse])
async def get_textbooks(
    grade_id: Optional[int] = None,
    subject_id: Optional[int] = None,
    medium: Optional[str] = None,
    q: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get public textbooks with filtering and pagination."""
    query = (
        db.query(Textbook)
        .options(joinedload(Textbook.grade), joinedload(Textbook.subject))
        .filter(Textbook.is_public == True)
    )
    if grade_id:
        query = query.filter(Textbook.grade_id == grade_id)
    if subject_id:
        query = query.filter(Textbook.subject_id == subject_id)
    if medium:
        query = query.filter(Textbook.medium == parse_medium(medium))
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(Textbook.title.ilike(pattern), Textbook.description.ilike(pattern))
        )

    textbooks = query.order_by(Textbook.created_at.desc()).offset(skip).limit(limit).all()
    return [serialize_document(t) for t in textbooks]


@router.get("/textbooks/{textbook_id}", response_model=TextbookResponse)
async def get_textbook(
    textbook_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """Get specific textbook (public or owned by current user)."""
    textbook = (
        db.query(Textbook)
        .options(joinedload(Textbook.grade), joinedload(Textbook.subject))
        .filter(Textbook.id == textbook_id)
        .first()
    )
    if not textbook:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Textbook not found")
    ensure_can_view(textbook, current_user)
    return serialize_document(textbook)


@router.delete("/textbooks/{textbook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_textbook(
    textbook_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a textbook (owner or admin/content_manager)."""
    textbook = db.query(Textbook).filter(Textbook.id == textbook_id).first()
    if not textbook:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Textbook not found")
    ensure_can_delete(textbook, current_user)

    try:
        GoogleDriveManager().delete_file(textbook.google_drive_id)
    except Exception as exc:
        logger.warning("Failed to delete textbook file from Google Drive: %s", exc)

    db.delete(textbook)
    db.commit()
    return None


# ==================== Study Notes Routes ====================


@router.post(
    "/study-notes/upload",
    response_model=GoogleDriveUploadResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(upload_rate_limiter)],
)
async def upload_study_notes(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    grade_id: int = Form(...),
    subject_id: int = Form(...),
    medium: str = Form(default="english"),
    lesson: Optional[str] = Form(None),
    is_public: bool = Form(default=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload new study notes to Google Drive and store metadata."""
    _require_verified_user(current_user)
    file_bytes = await read_and_validate_upload(file)
    grade, subject = verify_grade_and_subject(db, grade_id, subject_id)
    medium_enum = parse_medium(medium)

    drive_manager = GoogleDriveManager()
    filename = f"StudyNote_{grade.id}_{subject.id}_{_utcnow_ts()}_{file.filename}"
    folder_id = _clean_folder_id(settings.google_drive_notes_folder_id)

    file_id, shareable_link = drive_manager.upload_file_from_bytes(
        file_bytes=file_bytes,
        filename=filename,
        mime_type=file.content_type or "application/pdf",
        folder_id=folder_id,
        description=description,
    )

    db_note = StudyNote(
        owner_id=current_user.id,
        grade_id=grade_id,
        subject_id=subject_id,
        title=title.strip(),
        description=description,
        medium=medium_enum,
        lesson=lesson,
        google_drive_id=file_id,
        google_drive_url=shareable_link,
        is_public=is_public,
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)

    return GoogleDriveUploadResponse(
        id=db_note.id,
        file_id=file_id,
        filename=file.filename or filename,
        google_drive_url=shareable_link,
        download_url=f"/api/files/download/{file_id}",
        preview_url=f"/api/files/preview/{file_id}",
        message="Study notes uploaded successfully!",
    )


@router.get("/study-notes/my", response_model=List[StudyNoteListResponse])
async def get_user_study_notes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get study notes uploaded by current user."""
    notes = (
        db.query(StudyNote)
        .options(joinedload(StudyNote.grade), joinedload(StudyNote.subject))
        .filter(StudyNote.owner_id == current_user.id)
        .order_by(StudyNote.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [serialize_document(n) for n in notes]


@router.get("/study-notes", response_model=List[StudyNoteListResponse])
async def get_study_notes(
    grade_id: Optional[int] = None,
    subject_id: Optional[int] = None,
    medium: Optional[str] = None,
    q: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get public study notes with filtering and pagination."""
    query = (
        db.query(StudyNote)
        .options(joinedload(StudyNote.grade), joinedload(StudyNote.subject))
        .filter(StudyNote.is_public == True)
    )
    if grade_id:
        query = query.filter(StudyNote.grade_id == grade_id)
    if subject_id:
        query = query.filter(StudyNote.subject_id == subject_id)
    if medium:
        query = query.filter(StudyNote.medium == parse_medium(medium))
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(StudyNote.title.ilike(pattern), StudyNote.description.ilike(pattern))
        )

    notes = query.order_by(StudyNote.created_at.desc()).offset(skip).limit(limit).all()
    return [serialize_document(n) for n in notes]


@router.get("/study-notes/{note_id}", response_model=StudyNoteResponse)
async def get_study_note(
    note_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """Get specific study note (public or owned by current user)."""
    note = (
        db.query(StudyNote)
        .options(joinedload(StudyNote.grade), joinedload(StudyNote.subject))
        .filter(StudyNote.id == note_id)
        .first()
    )
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study note not found")
    ensure_can_view(note, current_user)
    return serialize_document(note)


@router.delete("/study-notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_study_note(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete study notes (owner or admin/content_manager)."""
    note = db.query(StudyNote).filter(StudyNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study note not found")
    ensure_can_delete(note, current_user)

    try:
        GoogleDriveManager().delete_file(note.google_drive_id)
    except Exception as exc:
        logger.warning("Failed to delete study note file from Google Drive: %s", exc)

    db.delete(note)
    db.commit()
    return None
