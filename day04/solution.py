from itertools import product
from math import ceil
from functools import lru_cache
from sys import *
from aoc import *

def solve(reader: Reader):
    setrecursionlimit(500000)
    lines = reader.read_lines()
    barcode = ''.join(lines)
    cnt = calc_without_finding_answer(barcode)

    print(cnt)

def calc_without_finding_answer(barcode):
    for i in range(1, len(barcode) + 1):
        pattern = barcode[:i]
        if not match(barcode, i):
            continue
        return i

    raise NotImplementedError("Not found solution for barcode: " + barcode)

def match(barcode, substring_size):
    for j in range(substring_size):
        c = '?'
        for k in range(j, len(barcode), substring_size):
            if barcode[k] == '?':
                continue
            if c != '?' and c != barcode[k]:
                return False
            c = barcode[k]
    return True

def calc_with_finding_answer(barcode):
    for i in range(1, len(barcode) + 1):
        print(i) # For tracking progress
        pattern = barcode[:i]
        if not compare_mul(pattern, barcode):
            continue
        if "?" not in pattern:
            continue
        
        for variant in generate(pattern):
            if compare_mul(variant, barcode):
                print("Correct substring is " + variant)
                return i
    raise NotImplementedError("Not found solution for barcode: " + barcode)

def generate(pattern):
    for variant in generate_rec('', pattern):
        yield variant

@lru_cache(maxsize=512_000)
def generate_rec(s, pattern):
    if len(s) == len(pattern):
        yield s
    else:
        i = len(s)
        if pattern[i] != '?':
            for variant in generate_rec(s + pattern[i], pattern):
                yield variant
        else:
            for c in 'roygbv':
                for variant in generate_rec(s + c, pattern):
                    yield variant    

def calc_rec(barcode):
    res = rec('', 0, barcode)

    if res == -1:
        print("Not found for barcode " + barcode)
        return -10000
    return res

@lru_cache(maxsize=512_000)
def rec(s, i, barcode):
    if s == barcode:
        return len(barcode)
    if barcode[i] != '?':
        new_s = s + barcode[i]
        if compare_mul(new_s, barcode):
            return i + 1
        return rec(new_s, i + 1, barcode)
    else:
        m = 1000000000
        for c in 'roygbv':
            new_s = s + c
            if compare_mul(new_s, barcode):
                return i + 1
            res = rec(new_s, i + 1, barcode)
            m = min(m, res)
        return m
    return -1

def calc_brute(barcode):
    for i in range(1, len(barcode) + 1):
        for s in product("roygbv", repeat=i):
            if compare_mul(s, barcode):
                return i
    raise NotImplementedError("Not found solution for barcode: " + barcode)

def compare_mul(s, barcode):
    mul = ceil(len(barcode) / len(s))
    return compare(''.join((s * mul)[:len(barcode)]), barcode)

def compare(s1, s2):
    for (c1, c2) in zip(s1, s2):
        if c1 == '?' or c2 == '?':
            continue
        if c1 != c2:
            return False
    return True

if __name__ == "__main__":
    run()
