from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# Grade Schemas
class GradeBase(BaseModel):
    """Base grade schema."""

    name: str = Field(..., min_length=1, max_length=50)
    level: int = Field(..., ge=1, le=100)
    description: Optional[str] = Field(None, max_length=255)


class GradeCreate(GradeBase):
    """Schema for creating a grade."""


class GradeResponse(GradeBase):
    """Schema for grade response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


# Subject Schemas
class SubjectBase(BaseModel):
    """Base subject schema."""

    grade_id: int
    name: str = Field(..., min_length=1, max_length=100)
    code: Optional[str] = Field(None, max_length=20)
    description: Optional[str] = Field(None, max_length=255)


class SubjectCreate(SubjectBase):
    """Schema for creating a subject."""


class SubjectResponse(SubjectBase):
    """Schema for subject response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


# Paper Schemas
class PaperBase(BaseModel):
    """Base paper schema."""

    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    paper_type: str = Field(
        ...,
        description="Type of paper: past_paper, provisional_paper, school_paper, model_paper, other",
    )
    medium: Optional[str] = Field(None, description="Medium/Language: sinhala, english, tamil")
    grade_id: int
    subject_id: int
    exam_year: Optional[int] = Field(None, ge=1900, le=2100)
    is_public: bool = False


class PaperCreate(PaperBase):
    """Schema for creating a paper."""


class PaperResponse(PaperBase):
    """Schema for paper response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    google_drive_id: str
    google_drive_url: Optional[str]
    grade_name: Optional[str] = None
    subject_name: Optional[str] = None
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class PaperListResponse(BaseModel):
    """Schema for paper list response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    paper_type: str
    medium: Optional[str]
    exam_year: Optional[int]
    grade_id: int
    subject_id: int
    grade_name: Optional[str] = None
    subject_name: Optional[str] = None
    owner_id: int
    is_public: bool
    created_at: datetime
    google_drive_id: Optional[str] = None
    google_drive_url: Optional[str]
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    thumbnail_url: Optional[str] = None


# Textbook Schemas
class TextbookBase(BaseModel):
    """Base textbook schema."""

    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    medium: Optional[str] = Field(None, description="Medium/Language: sinhala, english, tamil")
    grade_id: int
    subject_id: int
    part: Optional[str] = Field(None, max_length=50)
    is_public: bool = True


class TextbookCreate(TextbookBase):
    """Schema for creating a textbook."""


class TextbookResponse(TextbookBase):
    """Schema for textbook response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: Optional[int] = None
    google_drive_id: str
    google_drive_url: Optional[str]
    grade_name: Optional[str] = None
    subject_name: Optional[str] = None
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class TextbookListResponse(BaseModel):
    """Schema for textbook list response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    medium: Optional[str]
    part: Optional[str]
    grade_id: int
    subject_id: int
    grade_name: Optional[str] = None
    subject_name: Optional[str] = None
    owner_id: Optional[int] = None
    is_public: bool
    created_at: datetime
    google_drive_id: Optional[str] = None
    google_drive_url: Optional[str]
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    thumbnail_url: Optional[str] = None


# StudyNote Schemas
class StudyNoteBase(BaseModel):
    """Base study note schema."""

    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    medium: Optional[str] = Field(None, description="Medium/Language: sinhala, english, tamil")
    grade_id: int
    subject_id: int
    lesson: Optional[str] = Field(None, max_length=255)
    is_public: bool = False


class StudyNoteCreate(StudyNoteBase):
    """Schema for creating a study note."""


class StudyNoteResponse(StudyNoteBase):
    """Schema for study note response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    google_drive_id: str
    google_drive_url: Optional[str]
    grade_name: Optional[str] = None
    subject_name: Optional[str] = None
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class StudyNoteListResponse(BaseModel):
    """Schema for study note list response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    medium: Optional[str]
    lesson: Optional[str]
    grade_id: int
    subject_id: int
    grade_name: Optional[str] = None
    subject_name: Optional[str] = None
    owner_id: int
    is_public: bool
    created_at: datetime
    google_drive_id: Optional[str] = None
    google_drive_url: Optional[str]
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    thumbnail_url: Optional[str] = None


# File Upload Response
class GoogleDriveUploadResponse(BaseModel):
    """Schema for Google Drive upload response."""

    id: Optional[int] = None
    file_id: str
    filename: str
    google_drive_url: str
    download_url: Optional[str] = None
    preview_url: Optional[str] = None
    message: str = "File uploaded successfully to Google Drive"
