"""Unit tests for TestSetGenerator (Tests 3.1-3.8)."""

import uuid
from types import SimpleNamespace
from typing import Any

import pytest
from scripts.core.testing.generator import TestSetGenerator
from scripts.core.testing.types import Persona

# --- Stub TestCaseRepository ---


class StubTestCaseRepository:
    """Stub repository that records created test cases."""

    def __init__(self) -> None:
        self.created: list[SimpleNamespace] = []

    def create(self, **kwargs: Any) -> SimpleNamespace:
        entity = SimpleNamespace(id=uuid.uuid4(), **kwargs)
        self.created.append(entity)
        return entity


# --- Fixtures ---

SIMPLE_TEMPLATE = (
    '[{"role": "user", "content": "Hi I am {{ persona.name }}"},'
    ' {"role": "assistant", "content": "Hello {{ persona.name }}",'
    ' "evaluators": ["exact_match"]}]'
)

THREE_TURN_TEMPLATE = """[
    {"role": "user", "content": "Hello from {{ persona.name }}"},
    {"role": "assistant", "content": "Hi there", "evaluators": ["exact_match"]},
    {"role": "user", "content": "How are you?"}
]"""


class TestTestSetGenerator:
    """Tests 3.1-3.8: TestSetGenerator functionality."""

    def test_generates_one_case_per_persona(self) -> None:
        """T3.1: One test case created per persona."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        personas = [
            Persona(name="Alice", traits=["friendly"], style="casual"),
            Persona(name="Bob", traits=["formal"], style="professional"),
        ]

        result = generator.generate(test_set_id, SIMPLE_TEMPLATE, personas)

        assert len(result) == 2
        assert len(repo.created) == 2

    def test_substitutes_persona_attributes(self) -> None:
        """T3.2: Persona attributes are rendered in template."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        personas = [Persona(name="Alice", traits=["friendly"], style="casual")]

        generator.generate(test_set_id, SIMPLE_TEMPLATE, personas)

        created = repo.created[0]
        assert created.turns[0]["content"] == "Hi I am Alice"

    def test_generates_correct_turn_structure(self) -> None:
        """T3.3: Generated turns have correct roles and content."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        personas = [Persona(name="Alice", traits=[], style="casual")]

        generator.generate(test_set_id, THREE_TURN_TEMPLATE, personas)

        turns = repo.created[0].turns
        assert len(turns) == 3
        assert turns[0]["role"] == "user"
        assert turns[1]["role"] == "assistant"
        assert turns[2]["role"] == "user"

    def test_handles_persona_with_empty_traits(self) -> None:
        """T3.4: Persona with empty traits list works correctly."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        template = (
            '[{"role": "user", "content": "Traits: '
            '{% for t in persona.traits %}{{ t }}{% endfor %}"}]'
        )

        personas = [Persona(name="Bob", traits=[], style="formal")]

        result = generator.generate(test_set_id, template, personas)

        assert len(result) == 1
        assert repo.created[0].turns[0]["content"] == "Traits: "

    def test_raises_value_error_for_invalid_json(self) -> None:
        """T3.5: Non-JSON template output raises ValueError."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        bad_template = "not valid json {{ persona.name }}"
        personas = [Persona(name="Alice", traits=[], style="casual")]

        with pytest.raises(ValueError):
            generator.generate(test_set_id, bad_template, personas)

    def test_raises_template_error_for_invalid_syntax(self) -> None:
        """T3.6: Invalid Jinja2 template raises TemplateError."""
        import jinja2

        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        bad_template = '[{"role": "user", "content": "{{ unclosed"}]'
        personas = [Persona(name="Alice", traits=[], style="casual")]

        with pytest.raises(jinja2.TemplateError):
            generator.generate(test_set_id, bad_template, personas)

    def test_names_cases_using_persona_name(self) -> None:
        """T3.7: Test case names contain persona name."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        personas = [Persona(name="Alice", traits=[], style="casual")]

        generator.generate(test_set_id, SIMPLE_TEMPLATE, personas)

        assert "Alice" in repo.created[0].name

    def test_links_cases_to_test_set(self) -> None:
        """T3.8: Created test cases have the correct test_set_id."""
        repo = StubTestCaseRepository()
        generator = TestSetGenerator(repo)  # type: ignore[arg-type]
        test_set_id = uuid.uuid4()

        personas = [
            Persona(name="Alice", traits=[], style="casual"),
            Persona(name="Bob", traits=[], style="formal"),
        ]

        generator.generate(test_set_id, SIMPLE_TEMPLATE, personas)

        for tc in repo.created:
            assert tc.test_set_id == test_set_id
