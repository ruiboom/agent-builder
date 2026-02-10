"""Tests for Alembic migration upgrade and downgrade."""

import os
import subprocess
from pathlib import Path

from sqlalchemy import create_engine, inspect, text

from tests.conftest import TEST_DATABASE_URL

PROJECT_ROOT = str(Path(__file__).resolve().parents[2])

EXPECTED_TABLES = {
    "agents",
    "graphs",
    "nodes",
    "edges",
    "prompts",
    "knowledge_bases",
    "documents",
    "document_chunks",
    "test_sets",
    "test_cases",
    "test_runs",
    "test_results",
}


def _run_alembic(*args: str) -> subprocess.CompletedProcess[str]:
    """Run alembic command with DATABASE_URL pointing to test database."""
    env = {**os.environ, "DATABASE_URL": TEST_DATABASE_URL}
    return subprocess.run(
        ["alembic", *args],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
        env=env,
    )


class TestAlembicMigrations:
    """Tests for Alembic upgrade and downgrade operations."""

    def test_upgrade_creates_all_tables(self):
        """Test 9.1: Upgrade creates all tables."""
        engine = create_engine(TEST_DATABASE_URL)

        # Drop all existing tables first for a clean state
        with engine.connect() as conn:
            conn.execute(text("DROP SCHEMA public CASCADE"))
            conn.execute(text("CREATE SCHEMA public"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()

        result = _run_alembic("upgrade", "head")
        assert result.returncode == 0, f"Alembic upgrade failed: {result.stderr}"

        inspector = inspect(engine)
        tables = set(inspector.get_table_names())

        for table in EXPECTED_TABLES:
            assert table in tables, f"Table '{table}' missing after migration"

        engine.dispose()

    def test_downgrade_drops_all_tables(self):
        """Test 9.2: Downgrade drops all tables."""
        engine = create_engine(TEST_DATABASE_URL)

        # Ensure we start from head
        with engine.connect() as conn:
            conn.execute(text("DROP SCHEMA public CASCADE"))
            conn.execute(text("CREATE SCHEMA public"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()

        _run_alembic("upgrade", "head")

        result = _run_alembic("downgrade", "base")
        assert result.returncode == 0, f"Alembic downgrade failed: {result.stderr}"

        inspector = inspect(engine)
        tables = set(inspector.get_table_names())

        for table in EXPECTED_TABLES:
            assert table not in tables, f"Table '{table}' still exists after downgrade"

        engine.dispose()
