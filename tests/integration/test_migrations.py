"""Tests for Alembic migration upgrade and downgrade."""

import subprocess

from sqlalchemy import create_engine, inspect, text

TEST_DATABASE_URL = "postgresql://localhost:5432/ruiboom_test"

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

        result = subprocess.run(
            ["alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
        )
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

        subprocess.run(
            ["alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
        )

        result = subprocess.run(
            ["alembic", "downgrade", "base"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"Alembic downgrade failed: {result.stderr}"

        inspector = inspect(engine)
        tables = set(inspector.get_table_names())

        for table in EXPECTED_TABLES:
            assert table not in tables, f"Table '{table}' still exists after downgrade"

        engine.dispose()
