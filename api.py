import uvicorn as uv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import health, stream, uploads


app = FastAPI(debug=settings.FASTAPI_DEBUG, title=settings.FASTAPI_TITLE)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(stream.router)
app.include_router(uploads.router)


if __name__ == "__main__":
    uv.run(app="api:app", host="0.0.0.0", port=settings.FASTAPI_PORT, reload=settings.FASTAPI_RELOAD)
