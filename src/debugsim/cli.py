"""Command-line entry point."""

import argparse
import sys
from pathlib import Path

from debugsim.spec import ScenarioError, load_scenario


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="debugsim", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check a scenario directory")
    validate.add_argument("scenario", type=Path)
    args = parser.parse_args(argv)

    try:
        spec = load_scenario(args.scenario)
    except ScenarioError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"{spec.name}: valid, {len(spec.defect_sites)} defect(s), {len(spec.traps)} trap(s)")
    return 0
