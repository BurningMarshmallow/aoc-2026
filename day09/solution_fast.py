from aoc import *
from helpers import *
from vec import *
from collections import deque
from functools import lru_cache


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
SHAPE_MASKS = {"|": 3, "-": 12, "F": 10, "7": 6, "L": 9, "J": 5}


def find_tile_with_two_connections(grid: list[list[str]], row: int, col: int) -> str | None:
    rows, cols = len(grid), len(grid[0])
    connected = set()
    for direction, (dr, dc) in DIRECTIONS.items():
        nr, nc = row + dr, col + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbor_shape = grid[nr][nc]
            if OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor_shape, set()):
                connected.add(direction)
    if len(connected) == 2:
        return SHAPES_BY_DIRECTIONS[frozenset(connected)]
    return None


def find_tile_with_two_possible_directions(grid: list[list[str]], row: int, col: int) -> str | None:
    rows, cols = len(grid), len(grid[0])
    possible = set()
    for direction, (dr, dc) in DIRECTIONS.items():
        nr, nc = row + dr, col + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbor_shape = grid[nr][nc]
            if neighbor_shape == "." or OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor_shape, set()):
                possible.add(direction)
    if len(possible) == 2:
        return SHAPES_BY_DIRECTIONS[frozenset(possible)]
    return None


def find_tile_to_change(grid: list[list[str]], row: int, col: int) -> str | None:
    for find in (
        find_tile_with_two_connections,
        find_tile_with_two_possible_directions,
    ):
        change = find(grid, row, col)
        if change is not None:
            return change
    return None


def deduce_tiles(grid: list[list[str]]) -> None:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    queue = deque((row, col) for row in range(rows) for col in range(cols)
                  if grid[row][col] == ".")
    while queue:
        row, col = queue.popleft()
        if grid[row][col] != ".":
            continue
        shape = find_tile_to_change(grid, row, col)
        if shape is None:
            continue
        grid[row][col] = shape
        for dr, dc in DIRECTIONS.values():
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == ".":
                queue.append((nr, nc))


def print_time(grid: list[list[str]]) -> int:
    return sum(
        PRINT_TIMES.get(tile, 0) * (1 + row + 1000 * col)
        for row, tiles in enumerate(grid)
        for col, tile in enumerate(tiles)
    )


def choose_damaged_tile(grid: list[list[str]]) -> tuple[int, int] | None:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    best = None
    best_count = 7
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] != ".":
                continue
            count = len(possible_tile_shapes(grid, row, col))
            if count < best_count:
                best, best_count = (row, col), count
                if count == 0:
                    return best
    return best


def possible_tile_shapes(grid: list[list[str]], row: int, col: int) -> set[str]:
    rows, cols = len(grid), len(grid[0])
    candidates = (set(PRINT_TIMES) if grid[row][col] == "." else {grid[row][col]})
    for direction, (dr, dc) in DIRECTIONS.items():
        nr, nc = row + dr, col + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            candidates = {shape for shape in candidates if direction not in CONNECTIONS_BY_SHAPE[shape]}
        else:
            neighbor = grid[nr][nc]
            if neighbor != ".":
                connects = OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor, set())
                candidates = {shape for shape in candidates if (direction in CONNECTIONS_BY_SHAPE[shape]) == connects}
    return candidates


def is_valid_board(grid: list[list[str]]) -> bool:
    """Check that a partial board has no contradictions."""
    rows, cols = len(grid), len(grid[0]) if grid else 0
    for row in range(rows):
        for col in range(cols):
            tile = grid[row][col]
            if tile == "#":
                continue

            candidates = (set(PRINT_TIMES) if tile == "." else {tile})
            for direction, (dr, dc) in DIRECTIONS.items():
                nr, nc = row + dr, col + dc
                if not (0 <= nr < rows and 0 <= nc < cols):
                    candidates = {shape for shape in candidates if direction not in CONNECTIONS_BY_SHAPE[shape]}
                    continue

                neighbor = grid[nr][nc]
                if neighbor == ".":
                    continue
                neighbor_connects = OPPOSITE[direction] in CONNECTIONS_BY_SHAPE.get(neighbor, set())
                candidates = {
                    shape for shape in candidates
                    if (direction in CONNECTIONS_BY_SHAPE[shape]) == neighbor_connects
                }
            if not candidates:
                return False
    return True


def is_single_circuit(grid: list[list[str]]) -> bool:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    traces = {
        (row, col)
        for row in range(rows)
        for col in range(cols)
        if grid[row][col] != "#"
    }
    if not traces or any(grid[row][col] not in CONNECTIONS_BY_SHAPE for row, col in traces):
        return False

    visited = set()
    stack = [next(iter(traces))]
    while stack:
        row, col = stack.pop()
        if (row, col) in visited:
            continue
        visited.add((row, col))
        for direction in CONNECTIONS_BY_SHAPE[grid[row][col]]:
            dr, dc = DIRECTIONS[direction]
            nr, nc = row + dr, col + dc
            if (nr, nc) not in traces:
                return False
            neighbor_shape = grid[nr][nc]
            if OPPOSITE[direction] not in CONNECTIONS_BY_SHAPE[neighbor_shape]:
                return False
            if (nr, nc) not in visited:
                stack.append((nr, nc))
    return visited == traces


def search(grid: list[list[str]]) -> int | None:
    if not is_valid_board(grid):
        return None

    return search_branch(grid)


def has_premature_loop(grid: list[list[str]], row: int, col: int) -> bool:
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
        for direction in CONNECTIONS_BY_SHAPE[grid[r][c]]:
            dr, dc = DIRECTIONS[direction]
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                return False
            shape = grid[nr][nc]
            if OPPOSITE[direction] not in CONNECTIONS_BY_SHAPE.get(shape, set()):
                return False
            if (nr, nc) not in seen:
                stack.append((nr, nc))
    return len(seen) < sum(tile != "#" for tiles in grid for tile in tiles)


@lru_cache(maxsize=65536)
def possible_direction_mask(tile: str, up: str, down: str, left: str, right: str) -> int:
    """Return the union of directions allowed by locally valid shapes."""
    possible = SHAPE_MASKS.values() if tile == "." else (SHAPE_MASKS[tile],)
    result = 0
    for shape in possible:
        for neighbor, direction, opposite in ((up, 1, 2), (down, 2, 1), (left, 4, 8), (right, 8, 4)):
            if neighbor != "." and bool(shape & direction) != bool(SHAPE_MASKS.get(neighbor, 0) & opposite):
                break
        else:
            result |= shape
    return result


def can_connect_all_tiles(grid: list[list[str]]) -> bool:
    """Check connectivity using all directions still locally possible."""
    if not grid or not grid[0]:
        return False
    width = len(grid[0]) + 2
    border = "#" * width
    board = border + "".join("#" + "".join(row) + "#" for row in grid) + border
    masks = bytearray(len(board))
    count = 0
    start = None
    for index in range(width, len(board) - width):
        tile = board[index]
        if tile == "#":
            continue
        mask = possible_direction_mask(tile, board[index - width], board[index + width], board[index - 1], board[index + 1])
        if not mask:
            return False
        masks[index] = mask
        count += 1
        start = index
    if start is None:
        return False

    visited = bytearray(len(board))
    visited[start] = 1
    stack = [start]
    reached = 0
    while stack:
        index = stack.pop()
        reached += 1
        mask = masks[index]
        for direction, offset, opposite in ((1, -width, 2), (2, width, 1), (4, -1, 8), (8, 1, 4)):
            neighbor = index + offset
            if mask & direction and masks[neighbor] & opposite and not visited[neighbor]:
                visited[neighbor] = 1
                stack.append(neighbor)
    return reached == count


def propagate_guess(grid: list[list[str]], row: int, col: int, shape: str, changes: list[tuple[int, int]]) -> bool:
    rows, cols = len(grid), len(grid[0])
    grid[row][col] = shape
    changes.append((row, col))
    queue = deque([(row, col)])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRECTIONS.values():
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            neighbor = grid[nr][nc]
            if neighbor == "#":
                continue
            candidates = possible_tile_shapes(grid, nr, nc)
            if not candidates:
                return False
            if neighbor == "." and len(candidates) == 1:
                grid[nr][nc] = next(iter(candidates))
                changes.append((nr, nc))
                queue.append((nr, nc))
    return not has_premature_loop(grid, row, col) and can_connect_all_tiles(grid)


def search_branch(grid: list[list[str]]) -> int | None:

    position = choose_damaged_tile(grid)
    if position is None:
        if any(tile == "." for tiles in grid for tile in tiles):
            return None
        return print_time(grid) if is_single_circuit(grid) else None

    row, col = position
    for shape in possible_tile_shapes(grid, row, col):
        changes = []
        valid = propagate_guess(grid, row, col, shape, changes)
        result = search_branch(grid) if valid else None
        for r, c in changes:
            grid[r][c] = "."
        if result is not None:
            return result
    return None


def solve(reader: Reader):
    """Solve the puzzle using the provided input reader."""
    grid: list[list[str]] = [
        [shape for shape in line] for line in reader.read_lines()
    ]
    deduce_tiles(grid)
    print(search(grid))
