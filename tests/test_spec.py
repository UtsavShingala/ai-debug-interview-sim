import json
import shutil
from pathlib import Path

import pytest

from debugsim.cli import main
from debugsim.spec import ScenarioError, load_scenario

TINY = Path(__file__).parent / "fixtures" / "scenarios" / "tiny"


@pytest.fixture
def scenario(tmp_path):
    return Path(shutil.copytree(TINY, tmp_path / "tiny"))


def edit(scenario, change):
    path = scenario / "scenario.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")


def test_loads_valid_scenario():
    spec = load_scenario(TINY)
    assert spec.name == "tiny"
    assert spec.defect_sites[0].file == "app/limits.py"


def trap(**overrides):
    return {"id": "t", "defect_id": "limit-boundary", "kind": "hint", "file": "t.md"} | overrides


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d.pop("image"), "image: Field required"),
        (lambda d: d.update(typo=1), "typo: Extra inputs"),
        (lambda d: d["format"].update(bug_count=2), "only 1 defects exist"),
        (lambda d: d["defect_sites"].append(d["defect_sites"][0]), "ids must be unique"),
        (lambda d: d["defect_sites"][0].update(line_start=3), "line_end must not be before"),
        (lambda d: d.update(hidden_tests=["tests/visible/test_limits.py"]), "overlap"),
        (lambda d: d.update(hidden_tests=["../outside"]), "relative path"),
        (lambda d: d.update(hidden_tests=["C:/outside"]), "relative path"),
        (lambda d: d.update(hidden_tests=["tests/nope"]), "missing files: tests/nope"),
        (lambda d: d.update(traps=[trap(defect_id="nope")]), "unknown defect 'nope'"),
        (lambda d: d.update(traps=[trap(kind="patch")]), "does not match trap_kind"),
    ],
)
def test_rejects_invalid_scenario(scenario, change, message):
    edit(scenario, change)
    with pytest.raises(ScenarioError, match=message):
        load_scenario(scenario)


def test_missing_config(tmp_path):
    with pytest.raises(ScenarioError, match="cannot read"):
        load_scenario(tmp_path)


def test_validate_command(tmp_path, capsys):
    assert main(["validate", str(TINY)]) == 0
    assert "tiny: valid" in capsys.readouterr().out
    assert main(["validate", str(tmp_path)]) == 1
    assert "error:" in capsys.readouterr().err
