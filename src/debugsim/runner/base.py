"""The boundary between the engine and whatever executes the tests."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol

from debugsim.spec import ScenarioSpec


class Outcome(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"


@dataclass(frozen=True)
class CaseResult:
    name: str
    outcome: Outcome
    message: str = ""


@dataclass(frozen=True)
class RunResult:
    cases: tuple[CaseResult, ...]
    duration_seconds: float
    timed_out: bool = False

    @property
    def passed(self) -> bool:
        """True only if tests ran and none failed, so an empty run is not a pass."""
        return (
            not self.timed_out
            and any(case.outcome is Outcome.PASSED for case in self.cases)
            and all(case.outcome in (Outcome.PASSED, Outcome.SKIPPED) for case in self.cases)
        )


class Runner(Protocol):
    def run(self, spec: ScenarioSpec, workspace: Path, tests: Sequence[str]) -> RunResult:
        """Run the given test paths against a workspace in isolation."""
        ...
