"""Command-line edge for the default report or a public JSON case."""
import argparse
from collections.abc import Sequence
from pathlib import Path

from hackorbit.case_protocol import result_json

from .case_runner import run_path
from .report import main as report_main


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hackorbit.p04_timing")
    parser.add_argument("--input", type=Path, help="run a versioned JSON case")
    parser.add_argument("--format", choices=("json",), default="json")
    arguments = parser.parse_args(argv)
    if arguments.input is None:
        report_main()
        return 0
    result = run_path(arguments.input)
    print(result_json(result), end="")
    return 0 if result.status == "ok" else 2
