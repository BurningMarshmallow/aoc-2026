from collections import Counter
from math import prod

from aoc import Reader


def solve(reader: Reader):
    ids = [int(line) for line in reader.read_lines()]
    counts = Counter(ids)
    three_least_common = counts.most_common()[:-4:-1]
    print(prod(value for value, _ in three_least_common))
