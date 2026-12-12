from aoc import Reader
from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush


@dataclass
class Room:
    recursive_map: list[str]
    mundane_map: list[str]


@dataclass(frozen=True, order=True)
class Doorway:
    row: int
    col: int
    side: str


def read_rooms(reader: Reader):
    blocks = [block for block in reader.read_blocks(parse=str) if block]
    rooms = {}
    for i in range(0, len(blocks), 3):
        name = blocks[i][0].removeprefix('Room "').removesuffix('":')
        recursive_map = blocks[i + 1]
        mundane_map = blocks[i + 2]
        rooms[name] = Room(recursive_map, mundane_map)
    return rooms


def door_distances(mundane_map):
    height, width = len(mundane_map), len(mundane_map[0])
    doors = {
        "up": (0, width // 2),
        "down": (height - 1, width // 2),
        "left": (height // 2, 0),
        "right": (height // 2, width - 1),
    }
    distances = {}
    for source, start in doors.items():
        queue = deque([start])
        visited = {start: 0}
        while queue:
            row, col = queue.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = row + dr, col + dc
                if (0 <= nr < height and 0 <= nc < width
                        and mundane_map[nr][nc] == "." and (nr, nc) not in visited):
                    visited[nr, nc] = visited[row, col] + 1
                    queue.append((nr, nc))
        distances[source] = {target: visited.get(position) for target, position in doors.items()}
    return distances


def mundane_door_distances(rooms):
    doorway_distances = {}
    for name, room in rooms.items():
        room_distances = {
            Doorway(0, 0, source): {Doorway(0, 0, target): distance for target, distance in targets.items()
                             if target != source and distance is not None}
            for source, targets in door_distances(room.mundane_map).items()
        }
        doorway_distances[name] = {door: targets for door, targets in room_distances.items() if targets}
    return doorway_distances


def doorway_in_map(doorway, room_row, room_col, room_side_size):
    return Doorway(
        room_row * room_side_size + doorway.row,
        room_col * room_side_size + doorway.col,
        doorway.side,
    )


def place_room_doorways(room_map, doorway_distances, room_side_size):
    graph = {}
    for room_row, row in enumerate(room_map):
        for room_col, room_name in enumerate(row):
            for room_doorway, targets in doorway_distances[room_name].items():
                map_doorway = doorway_in_map(room_doorway, room_row, room_col, room_side_size)
                graph[map_doorway] = {}
                for room_target, steps in targets.items():
                    map_target = doorway_in_map(room_target, room_row, room_col, room_side_size)
                    graph[map_doorway][map_target] = steps
    return graph


def connect_adjacent_rooms(graph, height, width, room_side_size):
    directions = {
        "up": (-1, 0, "down"), "down": (1, 0, "up"),
        "left": (0, -1, "right"), "right": (0, 1, "left"),
    }
    for state, neighbors in graph.items():
        dr, dc, opposite = directions[state.side]
        neighbor = Doorway(state.row + dr, state.col + dc, opposite)
        if 0 <= neighbor.row < height * room_side_size and 0 <= neighbor.col < width * room_side_size and neighbor in graph:
            neighbors[neighbor] = 1


def build_room_graph(room_map, doorway_distances, room_side_size):
    graph = place_room_doorways(room_map, doorway_distances, room_side_size)
    connect_adjacent_rooms(graph, len(room_map), len(room_map[0]), room_side_size)
    return graph


def boundary_door_distances(graph, height, width):
    boundary = {
        state for state in graph
        if (state.side == "up" and state.row == 0
            or state.side == "down" and state.row == height - 1
            or state.side == "left" and state.col == 0
            or state.side == "right" and state.col == width - 1)
    }
    result = {}
    for source in boundary:
        best = {source: 0}
        queue = [(0, source)]
        while queue:
            distance, state = heappop(queue)
            if distance != best[state]:
                continue
            for neighbor, steps in graph[state].items():
                new_distance = distance + steps
                if new_distance < best.get(neighbor, float("inf")):
                    best[neighbor] = new_distance
                    heappush(queue, (new_distance, neighbor))
        targets = {target: best[target] for target in boundary if target != source and target in best}
        if targets:
            result[source] = targets
    return result


def sparse_expanded_door_distances(rooms, expansions):
    doorway_distances = mundane_door_distances(rooms)
    recursive_map_width = len(rooms["T"].recursive_map)
    # Room side size is the number of mundane-room positions along one side.
    room_side_size = 1
    for _ in range(expansions + 1):
        next_distances = {}
        for name, room in rooms.items():
            room_map = room.recursive_map
            graph = build_room_graph(room_map, doorway_distances, room_side_size)
            next_distances[name] = boundary_door_distances(
                graph, len(room_map) * room_side_size, len(room_map[0]) * room_side_size
            )
        doorway_distances = next_distances
        room_side_size *= recursive_map_width
    return doorway_distances


def solve(reader: Reader):
    rooms = read_rooms(reader)
    doorway_distances = sparse_expanded_door_distances(rooms, 8)["T"]
    answer = min(
        (distance for source, targets in doorway_distances.items() if source.side == "left"
         for target, distance in targets.items() if target.side == "right"),
        default=None,
    )
    print(answer)
    return answer
