from aoc import *
from helpers import *
from vec import *

def sum_of(n):
    return n * (n + 1) // 2

def num_of_steps(seed, start):
    if start <= len(seed):
        return 0

    steps = 0
    while True:
        steps += 1
        if len(seed) + sum_of(steps) >= start:
            return steps

def locate_origin(seed, i):
    if i <= len(seed):
        return seed[i - 1]
    
    steps = num_of_steps(seed, i)
    offset = fix_index(seed, i)

    return locate_origin(seed, steps + offset)

def fix_index(seed, i):
    if i <= len(seed):
        return i
    
    steps = num_of_steps(seed, i)
    start = len(seed) + sum_of(steps - 1) + 1
    end = start + steps - 1

    return end - (i - start) - start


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
