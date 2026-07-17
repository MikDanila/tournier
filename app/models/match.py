from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Match(Base):
    __tablename__ = "match"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournament.id"), nullable=False)
    team1_id: Mapped[int] = mapped_column(ForeignKey("team.id"), nullable=False)
    team2_id: Mapped[int] = mapped_column(ForeignKey("team.id"), nullable=False)
    map_name: Mapped[str] = mapped_column(String(100), nullable=False)
    team1_score: Mapped[int] = mapped_column(default=0)
    team2_score: Mapped[int] = mapped_column(default=0)
    winner_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)
    round: Mapped[int] = mapped_column(nullable=False, default=1)
    match_order: Mapped[int] = mapped_column(nullable=False, default=1)

    tournament = relationship("Tournament", back_populates="matches")
    team1 = relationship("Team", foreign_keys=[team1_id], back_populates="matches_as_team1")
    team2 = relationship("Team", foreign_keys=[team2_id], back_populates="matches_as_team2")
    winner = relationship("Team", foreign_keys=[winner_id], back_populates="matches_as_winner")
