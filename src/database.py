"""SQLite veri katmanı — işlenmiş video kaydı."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

Base = declarative_base()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ProcessedVideo(Base):
    __tablename__ = "processed_videos"

    id = Column(String, primary_key=True)
    title = Column(String)
    channel = Column(String)
    processed_at = Column(DateTime, default=_utcnow)


def init_db(db_path: str = "agent_memory.db") -> Session:
    """Veritabanını başlatır ve session döndürür."""
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    return session_factory()
