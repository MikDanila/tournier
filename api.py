import os

from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn as uv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.config import settings
from app.database import get_db
from app.models import Match, Stream, Tournament
from app.stream_template import build_stream_html
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse


# Pydantic models for response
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
    tournament: "TournamentInfo"

    class Config:
        from_attributes = True


class TournamentInfo(BaseModel):
    id: int
    name: str
    teams: list[TeamInfo]

    class Config:
        from_attributes = True


MatchInfo.model_rebuild()


class StreamDataResponse(BaseModel):
    html_md5: str
    style_md5: str
    match: MatchInfo | None = None
    tournament: TournamentInfo | None = None


app = FastAPI(debug=settings.FASTAPI_DEBUG, title=settings.FASTAPI_TITLE)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {
        "health": "ok"
    }


@app.get("/stream/{uuid}/data")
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

    # Get html_md5 and style_md5 from overlay_template
    overlay_template = stream.overlay_template

    response_data = {
        "html_md5": overlay_template.html_md5,
        "style_md5": overlay_template.style_md5,
    }

    if stream.match_id is not None:
        # Load match with all relations
        match_stmt = (
            select(Match)
            .where(Match.id == stream.match_id)
            .options(
                selectinload(Match.team1),
                selectinload(Match.team2),
                selectinload(Match.winner),
                selectinload(Match.tournament).selectinload(Tournament.teams),
            )
        )
        match_result = await session.execute(match_stmt)
        match = match_result.scalar_one()
        response_data["match"] = match
    else:
        # Load tournament with teams relation
        tournament_stmt = (
            select(Tournament)
            .where(Tournament.id == stream.tournament_id)
            .options(selectinload(Tournament.teams))
        )
        tournament_result = await session.execute(tournament_stmt)
        tournament = tournament_result.scalar_one()
        response_data["tournament"] = tournament

    return StreamDataResponse(**response_data)


@app.get("/stream/{uuid}", response_class=HTMLResponse)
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


@app.get("/uploads/{filename}")
async def get_upload(filename: str):
    """Serve a file from settings.UPLOADS_DIR, or 404 if it is missing."""
    # Reject any path separators or parent references; expected names are
    # "<uuid>.<ext>" produced by the upload flow in pages/teams.py.
    if (
        not filename
        or "/" in filename
        or "\\" in filename
        or filename in {".", ".."}
        or ".." in filename.split("/")
    ):
        raise HTTPException(status_code=404, detail="Not found")

    uploads_abs = os.path.abspath(settings.UPLOADS_DIR)
    filepath = os.path.abspath(os.path.join(uploads_abs, filename))

    # Ensure the resolved path is still inside UPLOADS_DIR.
    if filepath != uploads_abs and not filepath.startswith(uploads_abs + os.sep):
        raise HTTPException(status_code=404, detail="Not found")

    if not os.path.isfile(filepath):
        raise HTTPException(status_code=404, detail="Not found")

    return FileResponse(filepath, content_disposition_type="inline")


if __name__ == "__main__":
    uv.run(app="api:app", host="0.0.0.0", port=settings.FASTAPI_PORT, reload=settings.FASTAPI_RELOAD)
