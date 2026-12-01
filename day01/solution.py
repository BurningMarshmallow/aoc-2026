from aoc import *
from collections import Counter
from math import prod

def solve(reader: Reader):
    ids = [int(line) for line in reader.read_lines()]
    ids_cnt = Counter(ids)
    print(prod(value for value, count in ids_cnt.most_common()[:-4:-1]))
