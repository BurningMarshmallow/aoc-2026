from aoc import *

def worst_case(ch):
    return "rvbgyo".index(ch)

def solve(reader: Reader):
    inp = reader.read_str()
    simulate(inp)
    inp = sorted(inp, key=worst_case)
    simulate(inp)

def simulate(program):
    pattern = "roygbv"
    dist = 0
    curr = 0
    for color in program:
        i = pattern.index(color)
        if i <= curr:
            dist += (6 - curr) + i
        else:
            dist += i - curr
        curr = i

    print(dist)
