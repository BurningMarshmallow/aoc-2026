from aoc import *
from helpers import *
from vec import *
from math import *


def solve(reader: Reader):
    grid, n, m = reader.read_grid_str()
    num_of_squares(grid, n, m, False)
    num_of_squares(grid, n, m, True)


def num_of_squares(grid, n, m, is_part_two):
    squares = set()
    for i in range(n):
        for j in range(m):
            if not is_tree(grid, V(i, j)):
                continue
            for k in range(0, i + 1):
                if not is_part_two and k != i:
                    continue
                for l in range(j, m):
                    if k == i and l == j:
                        continue
                    diff = [k - i, l - j]
                    if is_tree(grid, V(k, l)):
                        opposite = V(k + diff[1], l - diff[0])
                        mirrored = V(i + diff[1], j - diff[0])
                        if not inside_grid(grid, mirrored):
                            continue
                        if not inside_grid(grid, opposite):
                            continue

                        if is_tree(grid, mirrored) and is_tree(grid, opposite):
                            vs = [
                                V(i, j),
                                V(k, l),
                                mirrored,
                                opposite,
                            ]
                            vs.sort()
                            vs = tuple(vs)
                            if vs in squares:
                                continue
                            squares.add(vs)

    print(len(squares))


def inside_grid(grid, v):
    return 0 <= v.x < len(grid) and 0 <= v.y < len(grid[0])

def is_tree(grid, v):
    return grid[v.x][v.y] == "#"
