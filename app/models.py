from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)


class Tournament(Base):
    __tablename__ = "tournament"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    teams = relationship("Team", back_populates="tournament", cascade="all, delete-orphan")
    matches = relationship("Match", back_populates="tournament", cascade="all, delete-orphan")
    streams = relationship("Stream", back_populates="tournament", cascade="all, delete-orphan")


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
