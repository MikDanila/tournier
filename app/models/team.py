from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournament.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    player1: Mapped[str] = mapped_column(String(100), nullable=False)
    player2: Mapped[str] = mapped_column(String(100), nullable=False)
    player3: Mapped[str] = mapped_column(String(100), nullable=False)
    avatar_url: Mapped[str] = mapped_column(String(500), nullable=False)

    tournament = relationship("Tournament", back_populates="teams")
    matches_as_team1 = relationship("Match", foreign_keys="Match.team1_id", back_populates="team1")
    matches_as_team2 = relationship("Match", foreign_keys="Match.team2_id", back_populates="team2")
    matches_as_winner = relationship("Match", foreign_keys="Match.winner_id", back_populates="winner")
