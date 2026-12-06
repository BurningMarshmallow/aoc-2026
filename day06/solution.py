from aoc import Reader
from vec import V
from collections import defaultdict, deque
from math import sqrt


def solve(reader: Reader):
    lines = reader.read_lines()
    adj = defaultdict(list)
    for line in lines:
        v, neighbors_str = line.split('-')
        for neighbor in neighbors_str.split(','):
            adj[int(v)].append(int(neighbor))
            adj[int(neighbor)].append(int(v))
    
    # 41x41 on real input
    n = len(adj)

    b = get_furthest_node(adj, 1)
    c = get_furthest_node(adj, b)
    
    paths = bfs_with_path(adj, b, c)
    radius = len(paths[c]) // 2
    # Part 1
    for i in range(1, n + 1):
        paths = bfs_with_path(adj, i)
        dists = paths_to_dists(paths)
        if max(dists.values()) == radius:
            print(i)
            break

    if n <= 9:
        return

    paths = bfs_with_path(adj, b, c, lambda x: len(adj[x]) != 4)
    n1, n2 = adj[c]
    x_path = paths[n1] + [c]
    y_path = paths[n2] + [c]
    
    bottom = x_path[:radius + 1]
    right = x_path[radius:]
    left = y_path[:radius + 1]
    top = y_path[radius:]
    
    lights = [V(47, 30), V(29, 59), V(56, 35)]
    lights_x = [v.x for v in lights]
    lights_y = [v.y for v in lights]
    xs = []
    ys = []
    for v in [1, 2, 3]:
        paths = bfs_with_path(adj, v)
        xs += [min([len(paths[u]) - 1 for u in bottom])]
        ys += [min([len(paths[u]) - 1 for u in left])]
    
    diffs_x = get_sorted_diffs(lights_x)
    diffs_y = get_sorted_diffs(lights_y)
    new_diffs_x = get_sorted_diffs(xs)
    new_diffs_y = get_sorted_diffs(ys)
#    print(diffs_x, diffs_y, new_diffs_x, new_diffs_y)
    
    paths = bfs_with_path(adj, 2026)
    x = min([len(paths[u]) - 1 for u in bottom])
    y = min([len(paths[u]) - 1 for u in left])
    # Single crutchy check for orientation
    if diffs_x == new_diffs_y and diffs_y == new_diffs_x[::-1]:
        size_len = int(sqrt(n))
        shift = V((size_len + 1 - y) - ys[0], xs[0] - x)
        new_v = lights[0] + shift
        print(new_v)


def get_sorted_diffs(coords):
    sorted_coords = sorted(coords)
    return [sorted_coords[1] - sorted_coords[0], sorted_coords[2] - sorted_coords[1]]

def get_furthest_node(adj, v):
    paths = bfs_with_path(adj, v)
    dists = paths_to_dists(paths)
    return max(dists, key=dists.get)
    
def paths_to_dists(paths):
    return {u: len(paths[u]) - 1 for u in paths}

def bfs_with_path(graph, start, end=None, good=None):
    paths = defaultdict(list)
    paths[start] = [start]
    visited = {start}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in visited:
                if good and not good(neighbor):
                    continue
                paths[neighbor] = paths[node] + [neighbor]
                if end and neighbor == end:
                    return paths
                visited.add(neighbor)
                queue.append(neighbor)
    return paths
