from collections import Counter

from aoc import Reader
from day02.solution import WORST_CASE_ORDER, simulate

def solve(reader: Reader):
    program = reader.read_str().strip()
    print(simulate(program))

    counts = Counter(program)
    worst_case_program = "".join(color * counts[color] for color in WORST_CASE_ORDER)
    print(simulate(worst_case_program))
