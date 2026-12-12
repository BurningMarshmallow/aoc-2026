from aoc import *
from helpers import *
from vec import *
from math import prod
from itertools import permutations

MAX_ITERATIVE_REGION_CELLS = 1000


def minimum_instructions(region):
    robots = [(r, c) for r, row in enumerate(region) for c, cell in enumerate(row) if cell == "@"]
    total = 0
    for start in robots:
        distance = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            if region[r][c] == "S":
                total += distance[r, c]
                break
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if (0 <= nr < len(region) and 0 <= nc < len(region[nr])
                        and region[nr][nc] != "#" and (nr, nc) not in distance):
                    distance[nr, nc] = distance[r, c] + 1
                    queue.append((nr, nc))
        else:
            raise ValueError("A robot cannot reach its shelter")
    return total


def shortest_route(region, start):
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    previous = {start: None}
    queue = deque([start])
    while queue:
        position = queue.popleft()
        r, c = position
        if region[r][c] == "S":
            route = []
            while previous[position] is not None:
                position, direction = previous[position]
                route.append(direction)
            return route[::-1]
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)
            if (0 <= nr < len(region) and 0 <= nc < len(region[nr])
                    and region[nr][nc] != "#" and neighbor not in previous):
                previous[neighbor] = (position, (dr, dc))
                queue.append(neighbor)
    return None


def permutation_broadcast(region):
    starts = [(r, c) for r, row in enumerate(region) for c, cell in enumerate(row) if cell == "@"]
    best = None
    for order in permutations(range(len(starts))):
        robots = starts.copy()
        instructions = 0
        for robot in order:
            route = shortest_route(region, robots[robot])
            if route is None:
                break
            for dr, dc in route:
                moved = []
                for r, c in robots:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < len(region) and 0 <= nc < len(region[nr]) and region[nr][nc] != "#":
                        moved.append((nr, nc))
                    else:
                        moved.append((r, c))
                robots = moved
                instructions += 1
        else:
            if all(region[r][c] == "S" for r, c in robots):
                best = instructions if best is None else min(best, instructions)
    if best is None:
        raise ValueError("Permutation heuristic found no solution")
    return best


def shelter_distances(region, starts):
    distances = []
    for robot in starts:
        route = shortest_route(region, robot)
        if route is None:
            return None
        r, c = robot
        for dr, dc in route:
            r, c = r + dr, c + dc
        shelter = (r, c)
        distance = {shelter: 0}
        pending = deque([shelter])
        while pending:
            r, c = pending.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if (0 <= nr < len(region) and 0 <= nc < len(region[nr])
                        and region[nr][nc] != "#" and (nr, nc) not in distance):
                    distance[nr, nc] = distance[r, c] + 1
                    pending.append((nr, nc))
        distances.append(distance)
    return distances


def shortest_broadcast_sequence(region, max_instructions=None, distances=None):
    start = tuple((r, c) for r, row in enumerate(region) for c, cell in enumerate(row) if cell == "@")
    directions = (("U", -1, 0), ("D", 1, 0), ("L", 0, -1), ("R", 0, 1))
    if max_instructions is not None and distances is None:
        distances = shelter_distances(region, start)
        if distances is None:
            return None
    previous = {start: None}
    queue = deque([(start, 0)])

    while queue:
        state, distance = queue.popleft()
        if all(region[r][c] == "S" for r, c in state):
            sequence = []
            while previous[state] is not None:
                state, instruction = previous[state]
                sequence.append(instruction)
            return "".join(reversed(sequence))

        if max_instructions is not None and distance >= max_instructions:
            continue

        for instruction, dr, dc in directions:
            next_state = tuple(
                (r + dr, c + dc)
                if (0 <= r + dr < len(region) and 0 <= c + dc < len(region[r + dr])
                    and region[r + dr][c + dc] != "#")
                else (r, c)
                for r, c in state
            )
            if (next_state not in previous and
                    (max_instructions is None or all(
                        distance + 1 + distances[i][position] <= max_instructions
                        for i, position in enumerate(next_state)
                    ))):
                previous[next_state] = (state, instruction)
                queue.append((next_state, distance + 1))

    return None


def iterative_broadcast_sequence(region):
    starts = tuple((r, c) for r, row in enumerate(region) for c, cell in enumerate(row) if cell == "@")
    distances = shelter_distances(region, starts)
    if distances is None:
        return None
    lower_bound = max((distance[start] for distance, start in zip(distances, starts)), default=0)
    state_limit = prod(len(distance) for distance in distances) - 1
    for bound in range(lower_bound, state_limit + 1):
        sequence = shortest_broadcast_sequence(region, bound, distances)
        if sequence is not None:
            return sequence
    return None


def solve(reader: Reader):
    regions = [block for block in reader.read_blocks(parse=list) if block]
    part1 = prod(minimum_instructions(region) for region in regions)
    print(f"Part 1: {part1}")
    results = []
    for index, region in enumerate(regions, 1):
        if sum(len(row) for row in region) > MAX_ITERATIVE_REGION_CELLS:
            sequence = shortest_broadcast_sequence(region, permutation_broadcast(region))
        else:
            sequence = iterative_broadcast_sequence(region)
        if sequence is None:
            raise ValueError(f"BFS found no solution for region {index}")
        results.append(len(sequence))
    print(f"Part 2: {prod(results)}")
    return part1
