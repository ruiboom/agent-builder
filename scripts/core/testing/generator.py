"""Test set generator — creates test cases from templates and personas."""

import json
from typing import Any
from uuid import UUID

import jinja2

from scripts.core.testing.types import Persona
from scripts.storage.repositories.test_case import TestCaseRepository


class TestSetGenerator:
    """Generates TestCase records from Jinja2 templates and Persona definitions."""

    def __init__(self, test_case_repo: TestCaseRepository) -> None:
        self._test_case_repo = test_case_repo

    def generate(
        self,
        test_set_id: UUID,
        template: str,
        personas: list[Persona],
    ) -> list[Any]:
        """Generate test cases by rendering a template with each persona.

        Each persona produces one TestCase. The template is rendered with
        the persona as a variable, then parsed as JSON into the turn schema.
        """
        env = jinja2.Environment(undefined=jinja2.StrictUndefined)
        compiled = env.from_string(template)

        created: list[Any] = []
        for persona in personas:
            rendered = compiled.render(persona=persona)

            try:
                turns = json.loads(rendered)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Template output for persona '{persona.name}' "
                    f"is not valid JSON: {exc}"
                ) from exc

            test_case = self._test_case_repo.create(
                test_set_id=test_set_id,
                name=f"Generated: {persona.name}",
                turns=turns,
            )
            created.append(test_case)

        return created
