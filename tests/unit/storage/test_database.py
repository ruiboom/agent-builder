"""Tests for database engine and session factory."""

from scripts.storage.database import get_engine, get_session_factory
from sqlalchemy import Engine
from sqlalchemy.orm import Session

TEST_DATABASE_URL = "postgresql://localhost:5432/ruiboom_test"


class TestGetEngine:
    """Tests for get_engine factory function."""

    def test_get_engine_returns_valid_engine(self):
        """Test 7.1: get_engine returns a valid SQLAlchemy Engine."""
        engine = get_engine(url=TEST_DATABASE_URL)

        assert isinstance(engine, Engine)
        with engine.connect() as conn:
            assert conn is not None

    def test_engine_reads_database_url_from_environment(self, monkeypatch):
        """Test 7.3: Engine factory reads DATABASE_URL from environment."""
        monkeypatch.setenv("DATABASE_URL", TEST_DATABASE_URL)
        engine = get_engine()

        assert isinstance(engine, Engine)


class TestGetSessionFactory:
    """Tests for get_session_factory function."""

    def test_session_factory_creates_bound_session(self):
        """Test 7.2: Session factory creates a session bound to the engine."""
        engine = get_engine(url=TEST_DATABASE_URL)
        session_factory = get_session_factory(engine)
        session = session_factory()

        assert isinstance(session, Session)
        session.close()
