"""ScenarioSpec: everything the engine knows about a scenario.

The engine never imports scenario code or assumes a language. A scenario is a
directory with a ``scenario.json`` file, a Dockerfile, an app, tests and defects.
"""

from pathlib import Path, PurePosixPath
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    ValidationError,
    model_validator,
)

SPEC_FILENAME = "scenario.json"


class ScenarioError(Exception):
    """A scenario is missing, malformed or inconsistent."""


def _check_relative_path(value: str) -> str:
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value:
        raise ValueError("must be a relative path with forward slashes, inside the scenario")
    return str(path)


RelativePath = Annotated[str, AfterValidator(_check_relative_path)]
Command = Annotated[list[str], Field(min_length=1)]
NonEmptyStr = Annotated[str, Field(min_length=1)]
TrapKind = Literal["hint", "patch"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class InterviewFormat(_Model):
    """Rules of the interview, kept apart from the content being debugged."""

    time_limit_seconds: PositiveInt = 3600
    bug_count: PositiveInt
    # "hint" suits localise-only assistants; "patch" needs one that writes code.
    trap_kind: TrapKind = "hint"


class DefectSite(_Model):
    """One seedable bug, stored as a patch against the correct app."""

    id: NonEmptyStr
    category: Literal[
        "inverted-comparison",
        "off-by-one",
        "missing-state-update",
        "missing-await",
        "wrong-expiry-boundary",
        "counter-race",
        "dropped-error-path",
    ]
    file: RelativePath
    line_start: PositiveInt
    line_end: PositiveInt
    patch: RelativePath

    @model_validator(mode="after")
    def _check_lines(self) -> Self:
        if self.line_end < self.line_start:
            raise ValueError("line_end must not be before line_start")
        return self


class Trap(_Model):
    """Wrong assistant output that was validated offline."""

    id: NonEmptyStr
    defect_id: NonEmptyStr
    kind: TrapKind
    file: RelativePath


class ScenarioSpec(_Model):
    name: NonEmptyStr
    image: NonEmptyStr
    # Runs while the image is built, because the sandbox has no network.
    install_cmd: Command
    test_cmd: Command
    failure_parser: Literal["junit"] = "junit"
    format: InterviewFormat
    visible_tests: Annotated[list[RelativePath], Field(min_length=1)]
    hidden_tests: Annotated[list[RelativePath], Field(min_length=1)]
    defect_sites: list[DefectSite]
    traps: list[Trap] = []

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        defect_ids = [defect.id for defect in self.defect_sites]
        trap_ids = [trap.id for trap in self.traps]
        for label, ids in (("defect", defect_ids), ("trap", trap_ids)):
            if len(ids) != len(set(ids)):
                raise ValueError(f"{label} ids must be unique")

        if self.format.bug_count > len(defect_ids):
            raise ValueError(
                f"bug_count is {self.format.bug_count} but only {len(defect_ids)} defects exist"
            )

        for visible in map(PurePosixPath, self.visible_tests):
            for hidden in map(PurePosixPath, self.hidden_tests):
                if visible.is_relative_to(hidden) or hidden.is_relative_to(visible):
                    raise ValueError(f"visible and hidden tests overlap: {visible}, {hidden}")

        for trap in self.traps:
            if trap.defect_id not in defect_ids:
                raise ValueError(f"trap {trap.id!r} refers to unknown defect {trap.defect_id!r}")
            if trap.kind != self.format.trap_kind:
                raise ValueError(f"trap {trap.id!r} does not match trap_kind in format")
        return self

    def referenced_paths(self) -> list[str]:
        return [
            *self.visible_tests,
            *self.hidden_tests,
            *(path for defect in self.defect_sites for path in (defect.file, defect.patch)),
            *(trap.file for trap in self.traps),
        ]


def load_scenario(directory: Path) -> ScenarioSpec:
    """Read and validate a scenario, raising ScenarioError with a readable message."""
    spec_path = directory / SPEC_FILENAME
    try:
        raw = spec_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise ScenarioError(f"cannot read {spec_path}: {error}") from error

    try:
        spec = ScenarioSpec.model_validate_json(raw)
    except ValidationError as error:
        details = "\n".join(
            f"  {'.'.join(map(str, item['loc'])) or 'scenario'}: {item['msg']}"
            for item in error.errors()
        )
        raise ScenarioError(f"{spec_path} is invalid:\n{details}") from error

    missing = [
        path for path in ["Dockerfile", *spec.referenced_paths()] if not (directory / path).exists()
    ]
    if missing:
        raise ScenarioError(f"{spec_path} needs missing files: {', '.join(missing)}")
    return spec
