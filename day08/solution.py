from aoc import *
from helpers import *
from vec import *

def sum_of(n):
    return n * (n + 1) // 2

def num_of_steps(seed, start):
    remaining = start - len(seed)
    if remaining <= 0:
        return 0

    low, high = 1, remaining
    while low < high:
        mid = (low + high) // 2
        if sum_of(mid) >= remaining:
            high = mid
        else:
            low = mid + 1
    return low

def locate_origin(seed, i):
    while i > len(seed):
        steps = num_of_steps(seed, i)
        end = len(seed) + sum_of(steps)
        i = steps + end - i
    return seed[i - 1]


def solve(reader: Reader):
    instructions = reader.read_lines()
    seed = instructions[0][len("Seed: "):]
    start = int(instructions[1][len("Password start: "):])
    length = int(instructions[2][len("Password length: "):])

    # Part 2
    # start += 100000000000000
    answer = ""
    for i in range(start, start + length):
        answer += locate_origin(seed, i)
    print(answer)
