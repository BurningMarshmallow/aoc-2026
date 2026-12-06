from collections import defaultdict, deque
from math import isqrt


KNOWN_POSITIONS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def read_graph(reader):
    graph = defaultdict(set)
    for line in reader.read_lines():
        node, neighbors = line.split('-')
        node = int(node)
        for neighbor in neighbors.split(','):
            neighbor = int(neighbor)
            graph[node].add(neighbor)
            graph[neighbor].add(node)
    return graph


def distances(graph, starts):
    result = {node: 0 for node in starts}
    queue = deque(result)
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in result:
                result[neighbor] = result[node] + 1
                queue.append(neighbor)
    return result


def grid_corners(graph):
    side = isqrt(len(graph))
    corners = [node for node in graph if len(graph[node]) == 2]
    corner = corners[0]
    from_corner = distances(graph, [corner])
    adjacent_corner = next(node for node in corners if from_corner.get(node) == side - 1)
    return side, corner, adjacent_corner, from_corner


def center_node(graph, side, from_corner):
    # Distances from opposite corners identify a diagonal through the center.
    opposite = max(from_corner, key=from_corner.get)
    from_opposite = distances(graph, [opposite])
    candidates = [node for node in graph if from_corner[node] == side - 1
                  and from_opposite[node] == side - 1]
    # The two distances identify a diagonal, so use a third corner as well.
    other = next(node for node in graph if len(graph[node]) == 2
                 and from_corner[node] == side - 1)
    from_other = distances(graph, [other])
    return next(node for node in candidates if from_other[node] == side - 1)


def edge_coordinates(graph, side, corner, adjacent_corner, from_corner, nodes):
    """Get requested coordinates from distances to two adjacent edges."""
    from_adjacent = distances(graph, [adjacent_corner])
    edge_x = [node for node in graph if from_corner[node] + from_adjacent[node] == side - 1]
    other_corner = next(node for node in graph if len(graph[node]) == 2
                        and from_corner[node] == side - 1 and node != adjacent_corner)
    from_other = distances(graph, [other_corner])
    edge_y = [node for node in graph if from_corner[node] + from_other[node] == side - 1]
    distance_to_x = distances(graph, edge_x)
    distance_to_y = distances(graph, edge_y)
    return {node: (distance_to_y[node], distance_to_x[node]) for node in nodes}


def orientations(point):
    x, y = point
    return ((x, y), (x, -y), (-x, y), (-x, -y),
            (y, x), (y, -x), (-y, x), (-y, -x))

def prepare(reader):
    graph = read_graph(reader)
    side, corner, adjacent, from_corner = grid_corners(graph)
    print(center_node(graph, side, from_corner))
    return graph, side, corner, adjacent, from_corner


def solve(reader):
    target = 2026
    graph, side, corner, adjacent, from_corner = prepare(reader)
    # The example has no light 2026; its expected answer covers part 1 only.
    if target not in graph:
        return
    known = KNOWN_POSITIONS
    coords = edge_coordinates(graph, side, corner, adjacent, from_corner, [*known, target])
    reference = next(iter(known))
    answers = set()
    for orientation in range(8):
        rotated = {node: orientations(point)[orientation] for node, point in coords.items()}
        dx = known[reference][0] - rotated[reference][0]
        dy = known[reference][1] - rotated[reference][1]
        if all((rotated[node][0] + dx, rotated[node][1] + dy) == position
               for node, position in known.items()):
            x, y = rotated[target]
            print((x + dx, y + dy))
