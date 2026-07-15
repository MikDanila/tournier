from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from contextlib import contextmanager

from app.config import settings

_engine = create_async_engine(settings.DATABASE_URL, echo=settings.SQL_DEBUG)
AsyncSessionLocal = async_sessionmaker(
    bind=_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


_SYNC_DATABASE_URL = settings.DATABASE_URL.replace("+aiosqlite", "")
_sync_engine = create_engine(_SYNC_DATABASE_URL, echo=settings.SQL_DEBUG)
SessionLocal = sessionmaker(bind=_sync_engine, class_=Session, expire_on_commit=False)

@contextmanager
def get_sync_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


Base = declarative_base()
