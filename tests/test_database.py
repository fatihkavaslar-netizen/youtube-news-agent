"""Database modulu testleri."""
from __future__ import annotations

import os
import tempfile

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.database import Base, ProcessedVideo, init_db


def _create_session(db_path: str):
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine)()


def test_init_db_creates_file(tmp_path):
    db_path = str(tmp_path / "test.db")
    session = init_db(db_path)
    try:
        assert os.path.exists(db_path)
    finally:
        session.close()
        session.bind.dispose()


def test_insert_and_query_video():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        engine, session = _create_session(db_path)
        try:
            session.add(
                ProcessedVideo(id="abc123", title="Test Video", channel="TestCH")
            )
            session.commit()

            result = session.query(ProcessedVideo).filter_by(id="abc123").first()
            assert result is not None
            assert result.title == "Test Video"
            assert result.channel == "TestCH"
            assert result.processed_at is not None
        finally:
            session.close()
            engine.dispose()


def test_duplicate_video_raises():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        engine, session = _create_session(db_path)
        try:
            session.add(ProcessedVideo(id="dup1", title="First", channel="CH"))
            session.commit()

            session.add(ProcessedVideo(id="dup1", title="Duplicate", channel="CH"))
            with pytest.raises(Exception):
                session.commit()
            session.rollback()
        finally:
            session.close()
            engine.dispose()
