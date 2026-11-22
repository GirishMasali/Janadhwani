from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.base import Base


class Location(Base):
    """Master reference for geographic areas, wards, and standard coordinates in Karnataka/Bengaluru."""
    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    area_name_en: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    area_name_kn: Mapped[str] = mapped_column(String(120), nullable=False)
    ward_number: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    city: Mapped[str] = mapped_column(String(100), default="Bengaluru", nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
