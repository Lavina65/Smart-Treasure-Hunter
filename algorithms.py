"""Search algorithms written from scratch using only the standard library."""
from collections import deque
from heapq import heappop, heappush
from world import neighbors


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct(parent, goal):
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def astar(start, goal, safe, size):
    """Return a path (including start and goal) and expanded-node count."""
    if start not in safe or goal not in safe:
        return [], 0
    # f = g + h: distance traveled plus estimated distance to goal.
    frontier = [(manhattan(start, goal), 0, start)]
    best_g = {start: 0}
    parent = {start: None}
    expanded = 0
    while frontier:
        _, g, current = heappop(frontier)
        if g != best_g[current]:
            continue  # Ignore obsolete priority queue entries.
        expanded += 1
        if current == goal:
            return reconstruct(parent, goal), expanded

        for cell in neighbors(current, size):
            if cell not in safe:
                continue
            new_g = g + 1
            if new_g < best_g.get(cell, float("inf")):
                best_g[cell] = new_g
                parent[cell] = current
                heappush(frontier, (new_g + manhattan(cell, goal), new_g, cell))
    return [], expanded


def dfs(start, goal, safe, size):
    """Iterative depth-first search; a stack explores one branch first."""
    if start not in safe or goal not in safe:
        return [], 0
    stack = [(start, [start])]
    seen = set()
    expanded = 0
    while stack:
        current, path = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        expanded += 1
        if current == goal:
            return path, expanded
        # Reverse the neighbor list to preserve the fixed direction order.
        for cell in reversed(neighbors(current, size)):
            if cell in safe and cell not in seen:
                stack.append((cell, path + [cell]))
    return [], expanded


def nearest_target(start, safe, visited, size):
    """Shared BFS target selection: nearest by actual safe-route distance.

    BFS only chooses a target, not its route. Both A* and DFS use exactly
    this rule, with deterministic neighbor order to resolve ties.
    """
    queue = deque([start])
    seen = {start}
    while queue:
        cell = queue.popleft()
        if cell not in visited:
            return cell
        for adjacent in neighbors(cell, size):
            if adjacent in safe and adjacent not in seen:
                seen.add(adjacent)
                queue.append(adjacent)
    return None
