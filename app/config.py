from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    HOSTNAME: str = "http://localhost:8000"
    DATABASE_URL: str = "sqlite+aiosqlite:///tournaments.db"
    UPLOADS_DIR: str = "uploads"
    FASTAPI_DEBUG: bool = True
    FASTAPI_TITLE: str = "Tournament Overlay API"
    FASTAPI_PORT: int = 8000
    FASTAPI_RELOAD: bool = True
    SQL_DEBUG: bool = True

settings = Settings()
