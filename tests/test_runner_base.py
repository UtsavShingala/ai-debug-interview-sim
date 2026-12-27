import pytest

from debugsim.runner.base import CaseResult, Outcome, RunResult


@pytest.mark.parametrize(
    ("outcomes", "timed_out", "expected"),
    [
        ([Outcome.PASSED, Outcome.SKIPPED], False, True),
        ([Outcome.PASSED, Outcome.FAILED], False, False),
        ([Outcome.PASSED, Outcome.ERROR], False, False),
        ([Outcome.SKIPPED], False, False),
        ([], False, False),
        ([Outcome.PASSED], True, False),
    ],
)
def test_run_passes_only_when_tests_ran_cleanly(outcomes, timed_out, expected):
    cases = tuple(CaseResult(name=str(i), outcome=o) for i, o in enumerate(outcomes))
    assert RunResult(cases, duration_seconds=0.1, timed_out=timed_out).passed is expected
