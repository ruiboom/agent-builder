"""Unit tests for TestCaseRepository (Tests 5.1-5.4)."""

from scripts.storage.repositories.test_case import TestCaseRepository


class TestTestCaseRepository:
    """Tests 5.1-5.4: TestCaseRepository CRUD operations."""

    def test_creates_test_case(self, db_session, create_test_set):
        """T5.1: Creates a TestCase with correct fields."""
        test_set = create_test_set()
        repo = TestCaseRepository(db_session)

        turns = [
            {"role": "user", "content": "hello"},
            {
                "role": "assistant",
                "content": "hi",
                "evaluators": ["exact_match"],
            },
        ]

        entity = repo.create(
            test_set_id=test_set.id,
            name="test-case-1",
            turns=turns,
        )

        assert entity.name == "test-case-1"
        assert entity.test_set_id == test_set.id
        assert entity.turns == turns

    def test_fetches_by_id(self, db_session, create_test_set):
        """T5.2: Fetches a TestCase by ID with correct fields."""
        test_set = create_test_set()
        repo = TestCaseRepository(db_session)

        created = repo.create(
            test_set_id=test_set.id,
            name="fetch-test",
            turns=[{"role": "user", "content": "hi"}],
        )

        fetched = repo.get_by_id(created.id)

        assert fetched is not None
        assert fetched.name == "fetch-test"
        assert fetched.id == created.id

    def test_lists_with_pagination(self, db_session, create_test_set):
        """T5.3: Lists TestCases with limit and offset."""
        test_set = create_test_set()
        repo = TestCaseRepository(db_session)

        for i in range(5):
            repo.create(
                test_set_id=test_set.id,
                name=f"case-{i}",
                turns=[],
            )

        results = repo.list(limit=2, offset=1)

        assert len(results) == 2

    def test_soft_deletes(self, db_session, create_test_set):
        """T5.4: Soft-deleted TestCase not returned by default queries."""
        test_set = create_test_set()
        repo = TestCaseRepository(db_session)

        created = repo.create(
            test_set_id=test_set.id,
            name="to-delete",
            turns=[],
        )

        repo.soft_delete(created.id)

        assert repo.get_by_id(created.id) is None
        assert repo.get_by_id(created.id, include_deleted=True) is not None
