from aoc import *
from helpers import *
from vec import *
from dataclasses import dataclass, field
from collections import deque


PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRECTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
SHAPES_BY_DIRECTIONS = {
    frozenset({"up", "down"}): "|",
    frozenset({"left", "right"}): "-",
    frozenset({"down", "right"}): "F",
    frozenset({"down", "left"}): "7",
    frozenset({"up", "right"}): "L",
    frozenset({"up", "left"}): "J",
}
CONNECTIONS_BY_SHAPE = {shape: directions for directions, shape in SHAPES_BY_DIRECTIONS.items()}


@dataclass
class Tile:
    shape: str
    possible_shapes: set[str] = field(init=False)

    def __post_init__(self):
        if self.shape == ".":
            self.possible_shapes = set(PRINT_TIMES)
        elif self.shape == "#":
            self.possible_shapes = set()
        else:
            self.possible_shapes = {self.shape}

    @property
    def base_print_time(self) -> int:
        return PRINT_TIMES.get(self.shape, 0)


def find_tile_with_two_connections(grid: list[list[Tile]], row: int, col: int) -> str | None:
    rows, cols = len(grid), len(grid[0])
    connected = set()
    for direction, (dr, dc) in DIRECTIONS.items():
        nr, nc = row + dr, col + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbor_shape = grid[nr][nc].shape
            if OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor_shape, set()):
                connected.add(direction)
    if len(connected) == 2:
        return SHAPES_BY_DIRECTIONS[frozenset(connected)]
    return None


def find_tile_with_two_possible_directions(grid: list[list[Tile]], row: int, col: int) -> str | None:
    rows, cols = len(grid), len(grid[0])
    possible = set()
    for direction, (dr, dc) in DIRECTIONS.items():
        nr, nc = row + dr, col + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbor_shape = grid[nr][nc].shape
            if neighbor_shape == "." or OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor_shape, set()):
                possible.add(direction)
    if len(possible) == 2:
        return SHAPES_BY_DIRECTIONS[frozenset(possible)]
    return None


def find_tile_to_change(grid: list[list[Tile]], row: int, col: int) -> str | None:
    for find in (
        find_tile_with_two_connections,
        find_tile_with_two_possible_directions,
    ):
        change = find(grid, row, col)
        if change is not None:
            return change
    return None


def deduce_tiles(grid: list[list[Tile]]) -> None:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    queue = deque((row, col) for row in range(rows) for col in range(cols)
                  if grid[row][col].shape == ".")
    while queue:
        row, col = queue.popleft()
        if grid[row][col].shape != ".":
            continue
        shape = find_tile_to_change(grid, row, col)
        if shape is None:
            continue
        grid[row][col] = Tile(shape)
        for dr, dc in DIRECTIONS.values():
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc].shape == ".":
                queue.append((nr, nc))


def print_time(grid: list[list[Tile]]) -> int:
    return sum(
        tile.base_print_time * (1 + row + 1000 * col)
        for row, tiles in enumerate(grid)
        for col, tile in enumerate(tiles)
    )


def choose_damaged_tile(grid: list[list[Tile]]) -> tuple[int, int] | None:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    best = None
    best_count = 7
    for row in range(rows):
        for col in range(cols):
            if grid[row][col].shape != ".":
                continue
            count = len(possible_tile_shapes(grid, row, col))
            if count < best_count:
                best, best_count = (row, col), count
                if count == 0:
                    return best
    return best


def possible_tile_shapes(grid: list[list[Tile]], row: int, col: int) -> set[str]:
    rows, cols = len(grid), len(grid[0])
    candidates = grid[row][col].possible_shapes.copy()
    for direction, (dr, dc) in DIRECTIONS.items():
        nr, nc = row + dr, col + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            candidates = {shape for shape in candidates if direction not in CONNECTIONS_BY_SHAPE[shape]}
        else:
            neighbor = grid[nr][nc]
            if neighbor.shape != ".":
                connects = OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor.shape, set())
                candidates = {shape for shape in candidates if (direction in CONNECTIONS_BY_SHAPE[shape]) == connects}
    return candidates


def is_valid_board(grid: list[list[Tile]]) -> bool:
    """Check that a partial board has no contradictions."""
    rows, cols = len(grid), len(grid[0]) if grid else 0
    for row in range(rows):
        for col in range(cols):
            tile = grid[row][col]
            if tile.shape == "#":
                continue

            candidates = tile.possible_shapes
            for direction, (dr, dc) in DIRECTIONS.items():
                nr, nc = row + dr, col + dc
                if not (0 <= nr < rows and 0 <= nc < cols):
                    candidates = {shape for shape in candidates if direction not in CONNECTIONS_BY_SHAPE[shape]}
                    continue

                neighbor = grid[nr][nc]
                if neighbor.shape == ".":
                    continue
                neighbor_connects = OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor.shape, set())
                candidates = {
                    shape for shape in candidates
                    if (direction in CONNECTIONS_BY_SHAPE[shape]) == neighbor_connects
                }
            if not candidates:
                return False
    return True


def is_single_circuit(grid: list[list[Tile]]) -> bool:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    traces = {
        (row, col)
        for row in range(rows)
        for col in range(cols)
        if grid[row][col].shape != "#"
    }
    if not traces or any(grid[row][col].shape not in CONNECTIONS_BY_SHAPE for row, col in traces):
        return False

    visited = set()
    stack = [next(iter(traces))]
    while stack:
        row, col = stack.pop()
        if (row, col) in visited:
            continue
        visited.add((row, col))
        for direction in CONNECTIONS_BY_SHAPE[grid[row][col].shape]:
            dr, dc = DIRECTIONS[direction]
            nr, nc = row + dr, col + dc
            if (nr, nc) not in traces:
                return False
            neighbor_shape = grid[nr][nc].shape
            if OPPOSITE[direction] not in CONNECTIONS_BY_SHAPE[neighbor_shape]:
                return False
            if (nr, nc) not in visited:
                stack.append((nr, nc))
    return visited == traces


def search(grid: list[list[Tile]]) -> int | None:
    if not is_valid_board(grid):
        return None

    return search_branch(grid)


def has_premature_loop(grid: list[list[Tile]], row: int, col: int) -> bool:
    """Detect a closed circuit formed by the trace at this position."""
    rows, cols = len(grid), len(grid[0])
    seen = set()
    stack = [(row, col)]
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        r, c = current
        for direction in CONNECTIONS_BY_SHAPE[grid[r][c].shape]:
            dr, dc = DIRECTIONS[direction]
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                return False
            shape = grid[nr][nc].shape
            if OPPOSITE[direction] not in CONNECTIONS_BY_SHAPE.get(shape, set()):
                return False
            if (nr, nc) not in seen:
                stack.append((nr, nc))
    return len(seen) < sum(tile.shape != "#" for tiles in grid for tile in tiles)


def can_connect_all_tiles(grid: list[list[Tile]]) -> bool:
    """Check whether possible connections can still join all trace tiles."""
    rows, cols = len(grid), len(grid[0]) if grid else 0
    candidates = {
        (row, col): possible_tile_shapes(grid, row, col)
        for row in range(rows)
        for col in range(cols)
        if grid[row][col].shape != "#"
    }
    if not candidates or any(not shapes for shapes in candidates.values()):
        return False

    visited = set()
    stack = [next(iter(candidates))]
    while stack:
        row, col = stack.pop()
        if (row, col) in visited:
            continue
        visited.add((row, col))
        for direction, (dr, dc) in DIRECTIONS.items():
            neighbor = (row + dr, col + dc)
            if neighbor not in candidates or neighbor in visited:
                continue
            if (any(direction in CONNECTIONS_BY_SHAPE[shape] for shape in candidates[(row, col)])
                    and any(OPPOSITE[direction] in CONNECTIONS_BY_SHAPE[shape] for shape in candidates[neighbor])):
                stack.append(neighbor)
    return len(visited) == len(candidates)


def propagate_guess(grid: list[list[Tile]], row: int, col: int, shape: str, changes: list[tuple[int, int]]) -> bool:
    rows, cols = len(grid), len(grid[0])
    grid[row][col] = Tile(shape)
    changes.append((row, col))
    queue = deque([(row, col)])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRECTIONS.values():
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            neighbor = grid[nr][nc]
            if neighbor.shape == "#":
                continue
            candidates = possible_tile_shapes(grid, nr, nc)
            if not candidates:
                return False
            if neighbor.shape == "." and len(candidates) == 1:
                grid[nr][nc] = Tile(next(iter(candidates)))
                changes.append((nr, nc))
                queue.append((nr, nc))
    return not has_premature_loop(grid, row, col) and can_connect_all_tiles(grid)


def search_branch(grid: list[list[Tile]]) -> int | None:

    position = choose_damaged_tile(grid)
    if position is None:
        if any(tile.shape == "." for tiles in grid for tile in tiles):
            return None
        return print_time(grid) if is_single_circuit(grid) else None

    row, col = position
    for shape in possible_tile_shapes(grid, row, col):
        changes = []
        valid = propagate_guess(grid, row, col, shape, changes)
        result = search_branch(grid) if valid else None
        for r, c in changes:
            grid[r][c] = Tile(".")
        if result is not None:
            return result
    return None


def solve(reader: Reader):
    """Solve the puzzle using the provided input reader."""
    grid: list[list[Tile]] = [
        [Tile(shape) for shape in line] for line in reader.read_lines()
    ]
    deduce_tiles(grid)
    print(search(grid))
