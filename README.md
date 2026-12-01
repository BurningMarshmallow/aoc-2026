# Advent of Code 2026

Python setup using only the standard library. The numbered folders are available
for your solutions; their presence does not imply a particular event length.

Infrastructure based on https://github.com/burlakov-nick/aoc-2025 repo.

1. Implement `solve(reader)` in the relevant `dayNN/solution.py`. The reader is
   an `aoc.Reader`; use methods such as `read_lines()` or `read_grid_int()` and
   print your answers from the solution.
2. Save your example input, expected answer and personal input locally as
   `inputs/dayNN/dayNN.example.txt`, `inputs/dayNN/dayNN.example.answer` and
   `inputs/dayNN/dayNN.txt`. The `inputs/` directory is ignored by Git.
3. Run `python3 run.py 1` (replace `1` with the day number). As in `aoc.py`,
   the runner prints `SAMPLE:` and `INPUT:` and runs the solution for each.
   It compares the example's returned value, or its last printed line if it
   returns `None`, with the expected answer before running the personal input.

Keep puzzle text and inputs out of public repositories. Add your own small test
cases alongside a solution if useful.

## Download your input

Log in at [Advent of Code](https://adventofcode.com/), then use your browser's
developer tools to find the `session` cookie for `adventofcode.com`. Run
`python3 download_input.py 1` and paste the cookie value at the hidden prompt.
Alternatively, set the `AOC_SESSION` environment variable before running it.
Treat this cookie like a password; do not commit or share it.

The downloader saves the response to `inputs/day01/day01.txt`. Empty placeholder files
are replaced; a nonempty input is preserved unless you pass `--force`. Examples
still need to be entered yourself. Each day must already be unlocked.
