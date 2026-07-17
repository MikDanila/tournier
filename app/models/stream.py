from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Stream(Base):
    __tablename__ = "stream"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    uuid: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    tournament_id: Mapped[int] = mapped_column(
        ForeignKey("tournament.id"), nullable=False
    )
    match_id: Mapped[int | None] = mapped_column(ForeignKey("match.id"), nullable=True)
    overlay_template_id: Mapped[int] = mapped_column(
        ForeignKey("overlay_template.id"), nullable=False
    )
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    tournament = relationship("Tournament", back_populates="streams")
    match = relationship("Match")
    overlay_template = relationship("OverlayTemplate", back_populates="streams")
