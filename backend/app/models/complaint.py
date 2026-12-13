import uuid
from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.base import Base, TimestampMixin


class Complaint(Base, TimestampMixin):
    """Core public grievance filed by citizens in Kannada."""
    __tablename__ = "complaints"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    complaint_text: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="kn", nullable=False)

    # Classification fields
    department_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
    )
    category_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    urgency: Mapped[str] = mapped_column(
        String(20), default="medium", nullable=False, index=True
    )  # low, medium, high, critical
    status: Mapped[str] = mapped_column(
        String(30), default="submitted", nullable=False, index=True
    )  # submitted, in_progress, resolved, rejected

    # Bilingual Summaries
    summary_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_kn: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Location Information
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    ward: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    area: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)

    # Non-sensitive citizen metadata (optional)
    citizen_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    citizen_contact: Mapped[str | None] = mapped_column(String(50), nullable=True)
    citizen_user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    duration: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Clustering / Deduplication grouping
    cluster_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    # Relationships
    department = relationship("Department", back_populates="complaints")
    category = relationship("Category", back_populates="complaints")
    predictions = relationship("ComplaintPrediction", back_populates="complaint", cascade="all, delete-orphan")
    embedding = relationship("ComplaintEmbedding", back_populates="complaint", uselist=False, cascade="all, delete-orphan")
    summary = relationship("Summary", back_populates="complaint", uselist=False, cascade="all, delete-orphan")
    status_history = relationship("ComplaintStatusHistory", back_populates="complaint", cascade="all, delete-orphan")
    feedback = relationship("ComplaintFeedback", back_populates="complaint", uselist=False, cascade="all, delete-orphan")


class ComplaintStatusHistory(Base):
    """Audit trail tracking complaint status changes over time."""
    __tablename__ = "complaint_status_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    complaint_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False, index=True
    )
    previous_status: Mapped[str | None] = mapped_column(String(30), nullable=True)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)
    changed_by_user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    # Relationships
    complaint = relationship("Complaint", back_populates="status_history")
    changed_by_user = relationship("User", back_populates="status_updates")


class ComplaintFeedback(Base):
    """Citizen satisfaction rating and feedback recorded after complaint resolution."""
    __tablename__ = "complaint_feedbacks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    complaint_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    complaint = relationship("Complaint", back_populates="feedback")
