from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import Boolean, Column, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from ..core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PaperType(str, PyEnum):
    """Enum for paper types."""

    PAST_PAPER = "past_paper"
    PROVISIONAL_PAPER = "provisional_paper"
    SCHOOL_PAPER = "school_paper"
    MODEL_PAPER = "model_paper"
    OTHER = "other"


class Medium(str, PyEnum):
    """Enum for document medium (language)."""

    SINHALA = "sinhala"
    ENGLISH = "english"
    TAMIL = "tamil"


class Paper(Base):
    """Paper document model (Past papers, Provisional papers, School papers, Model papers, etc.)."""

    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    grade_id = Column(Integer, ForeignKey("grades.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False, index=True)

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    paper_type = Column(Enum(PaperType), nullable=False, index=True)
    medium = Column(Enum(Medium), nullable=True, index=True)
    exam_year = Column(Integer, nullable=True)
    google_drive_id = Column(String(255), nullable=False)
    google_drive_url = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=_utcnow, index=True)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)
    is_public = Column(Boolean, default=False)

    # Relationships
    owner = relationship("User", foreign_keys=[owner_id], back_populates="papers")
    grade = relationship("Grade", back_populates="papers")
    subject = relationship("Subject", back_populates="papers")

    def __repr__(self) -> str:
        return f"<Paper(id={self.id}, title={self.title}, paper_type={self.paper_type})>"


class Textbook(Base):
    """Textbook document model."""

    __tablename__ = "textbooks"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    grade_id = Column(Integer, ForeignKey("grades.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False, index=True)

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    medium = Column(Enum(Medium), nullable=True, index=True)
    part = Column(String(50), nullable=True)
    google_drive_id = Column(String(255), nullable=False)
    google_drive_url = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=_utcnow, index=True)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)
    is_public = Column(Boolean, default=True)

    # Relationships
    owner = relationship("User", foreign_keys=[owner_id], back_populates="textbooks")
    grade = relationship("Grade", back_populates="textbooks")
    subject = relationship("Subject", back_populates="textbooks")

    def __repr__(self) -> str:
        return f"<Textbook(id={self.id}, title={self.title}, part={self.part})>"


class StudyNote(Base):
    """Study notes document model (uploaded documents for specific lessons/chapters)."""

    __tablename__ = "study_notes_documents"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    grade_id = Column(Integer, ForeignKey("grades.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False, index=True)

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    medium = Column(Enum(Medium), nullable=True, index=True)
    lesson = Column(String(255), nullable=True)
    google_drive_id = Column(String(255), nullable=False)
    google_drive_url = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=_utcnow, index=True)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)
    is_public = Column(Boolean, default=False)

    # Relationships
    owner = relationship("User", foreign_keys=[owner_id], back_populates="study_note_documents")
    grade = relationship("Grade", back_populates="study_notes")
    subject = relationship("Subject", back_populates="study_notes")

    def __repr__(self) -> str:
        return f"<StudyNote(id={self.id}, title={self.title}, owner_id={self.owner_id})>"
