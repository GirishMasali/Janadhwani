from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.base import Base


class Summary(Base):
    """Bilingual summarized view of complaints for administrators and public records."""
    __tablename__ = "summaries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    complaint_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    summary_en: Mapped[str] = mapped_column(Text, nullable=False)
    summary_kn: Mapped[str | None] = mapped_column(Text, nullable=True)
    model_name: Mapped[str] = mapped_column(String(100), default="deterministic_template", nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), default="v1.0", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    complaint = relationship("Complaint", back_populates="summary")
