import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import settings

router = APIRouter()


@router.get("/uploads/{filename}")
async def get_upload(filename: str):
    """Serve a file from settings.UPLOADS_DIR, or 404 if it is missing."""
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

    if filepath != uploads_abs and not filepath.startswith(uploads_abs + os.sep):
        raise HTTPException(status_code=404, detail="Not found")

    if not os.path.isfile(filepath):
        raise HTTPException(status_code=404, detail="Not found")

    return FileResponse(filepath, content_disposition_type="inline")
