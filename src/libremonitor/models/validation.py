"""Validation record models."""

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import DateTime, Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from libremonitor.models import Base


class ValidationType(PyEnum):
    """Validation protocol type."""
    IQ = "iq"  # Installation Qualification
    OQ = "oq"  # Operational Qualification
    PQ = "pq"  # Performance Qualification


class ValidationStatus(PyEnum):
    """Validation record status."""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"


class ValidationRecord(Base):
    """Validation protocol record."""
    __tablename__ = "validation_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    validation_type: Mapped[ValidationType] = mapped_column(Enum(ValidationType))
    version: Mapped[str] = mapped_column(String(20))
    status: Mapped[ValidationStatus] = mapped_column(Enum(ValidationStatus))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_by: Mapped[str] = mapped_column(String(100))
    approved_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_path: Mapped[str] = mapped_column(String(255))
    evidence_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
