import uuid
from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.db.base import Base, TimestampMixin


class DuplicateRelation(Base):
    """Pairwise duplicate or suspected similarity relationships between complaints."""
    __tablename__ = "duplicate_relations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_complaint_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_complaint_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False, index=True
    )
    similarity_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    duplicate_status: Mapped[str] = mapped_column(
        String(30), default="suspected", nullable=False, index=True
    )  # duplicate, suspected, not_duplicate
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ComplaintCluster(Base, TimestampMixin):
    """High-level cluster grouping recurring or duplicate complaints by area and issue."""
    __tablename__ = "complaint_clusters"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    cluster_name: Mapped[str] = mapped_column(String(200), nullable=False)
    department_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("departments.id", ondelete="SET NULL"), nullable=True
    )
    category_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True
    )
    area: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    representative_complaint_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("complaints.id", ondelete="SET NULL"), nullable=True
    )
    complaint_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
