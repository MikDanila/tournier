from fastapi import Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRouter
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Match, Stream, Tournament
from app.stream_template import build_stream_html


class TeamInfo(BaseModel):
    id: int
    name: str
    player1: str
    player2: str
    player3: str
    avatar_url: str

    class Config:
        from_attributes = True


class MatchInfo(BaseModel):
    id: int
    tournament_id: int
    team1_id: int
    team2_id: int
    map_name: str
    team1_score: int
    team2_score: int
    winner_id: int | None
    round: int
    match_order: int
    team1: TeamInfo
    team2: TeamInfo
    winner: TeamInfo | None

    class Config:
        from_attributes = True


class TournamentInfo(BaseModel):
    id: int
    name: str
    teams: list[TeamInfo]

    class Config:
        from_attributes = True


class StreamDataResponse(BaseModel):
    html_md5: str
    style_md5: str
    match: MatchInfo | None = None
    tournament: TournamentInfo | None = None


router = APIRouter()


@router.get("/stream/{uuid}/data", response_model=StreamDataResponse)
async def get_stream_data(uuid: str, session: AsyncSession = Depends(get_db)) -> StreamDataResponse:
    stmt = (
        select(Stream)
        .where(Stream.uuid == uuid)
        .options(selectinload(Stream.overlay_template))
    )
    result = await session.execute(stmt)
    stream = result.scalar_one_or_none()

    if stream is None:
        raise HTTPException(status_code=404, detail="Stream not found")

    overlay_template = stream.overlay_template

    response_data = {
        "html_md5": overlay_template.html_md5,
        "style_md5": overlay_template.style_md5,
    }

    if stream.match_id is not None:
        match_stmt = (
            select(Match)
            .where(Match.id == stream.match_id)
            .options(
                selectinload(Match.team1),
                selectinload(Match.team2),
                selectinload(Match.winner),
            )
        )
        match_result = await session.execute(match_stmt)
        match = match_result.scalar_one()
        response_data["match"] = match
    else:
        tournament_stmt = (
            select(Tournament)
            .where(Tournament.id == stream.tournament_id)
            .options(selectinload(Tournament.teams))
        )
        tournament_result = await session.execute(tournament_stmt)
        tournament = tournament_result.scalar_one()
        response_data["tournament"] = tournament

    return StreamDataResponse(**response_data)


@router.get("/stream/{uuid}", response_class=HTMLResponse)
async def get_stream(uuid: str, session: AsyncSession = Depends(get_db)):
    stmt = (
        select(Stream)
        .where(Stream.uuid == uuid)
        .options(selectinload(Stream.overlay_template))
    )
    result = await session.execute(stmt)
    stream = result.scalar_one_or_none()

    if stream is None:
        raise HTTPException(status_code=404, detail="Stream not found")

    overlay_template = stream.overlay_template

    return build_stream_html(
        stream.name,
        uuid,
        overlay_template.html,
        overlay_template.style,
        overlay_template.html_md5,
        overlay_template.style_md5,
    )
