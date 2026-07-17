from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class OverlayTemplate(Base):
    __tablename__ = "overlay_template"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    html: Mapped[str] = mapped_column(Text, nullable=False)
    html_md5: Mapped[str] = mapped_column(String(32), nullable=False)
    style: Mapped[str] = mapped_column(Text, nullable=False)
    style_md5: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    streams = relationship("Stream", back_populates="overlay_template")
