"""Run a day's solution on the example and personal input."""

import argparse
import importlib
from pathlib import Path

import aoc


ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=int, help="day number (1–25)")
    args = parser.parse_args()
    if not 1 <= args.day <= 25:
        parser.error("day must be between 1 and 25")

    day = f"day{args.day:02d}"
    solve = importlib.import_module(f"{day}.solution").solve
    inputs = ROOT / "inputs" / day
    try:
        aoc.run(
            solve,
            sample_path=inputs / f"{day}.example.txt",
            answer_path=inputs / f"{day}.example.answer",
            input_path=inputs / f"{day}.txt",
        )
    except FileNotFoundError as error:
        raise SystemExit(f"missing input file: {error.filename}") from error


if __name__ == "__main__":
    main()
