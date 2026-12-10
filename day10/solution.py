import heapq
import sys
from collections import deque

DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]
OPEN_TILES = (".", "@", "S")

data = sys.stdin.read().strip()


Grid = list[list[str]]
Coordinate = tuple[int, int]
CoordinateGroup = tuple[Coordinate, ...]


def parse_grids(data: str) -> list[Grid]:
    lines = data.splitlines()

    grids: list[Grid] = []

    grid: Grid = []

    for line in lines:
        if line == "":
            grids.append(grid)
            grid = []
            continue

        grid.append(list(line))

    grids.append(grid)

    return grids


def find_positions_of_char(grid: Grid, char: str) -> list[Coordinate]:
    char_positions: list[Coordinate] = []

    for row in range(len(grid)):
        for column in range(len(grid[row])):
            if grid[row][column] == char:
                char_positions.append((row, column))

    return char_positions


def manhattan(start: Coordinate, goal: Coordinate) -> int:
    x_a, y_a = start
    x_b, y_b = start

    return abs(x_a - x_b) + abs(y_a - y_b)


def get_shortest_distance_pairs(
    start_positions: list[Coordinate], goal_positions: list[Coordinate]
) -> list[tuple[Coordinate, Coordinate]]:
    remaining = list(goal_positions)

    pairs: list[tuple[Coordinate, Coordinate]] = []

    for start_position in start_positions:
        nearest = min(remaining, key=lambda goal: manhattan(start_position, goal))

        remaining.remove(nearest)

        pairs.append((start_position, nearest))

    return pairs


def create_path[Node](current_node: Node, came_from: dict[Node, Node]) -> list[Node]:
    path: list[Node] = []

    while current_node in came_from:
        path.append(current_node)
        current_node = came_from[current_node]

    path.append(current_node)

    return path[::-1]


def out_of_bounds(grid: Grid, row: int, column: int) -> bool:
    row_length = len(grid)
    column_length = len(grid[0])

    return bool(row >= row_length or row < 0 or column >= column_length or column < 0)


def is_open(grid: Grid, row: int, column: int) -> bool:
    return not out_of_bounds(grid, row, column) and grid[row][column] in OPEN_TILES


def a_star(start: Coordinate, goal: Coordinate, grid: Grid) -> list[Coordinate] | None:
    def heuristics(current_node: Coordinate, goal: Coordinate) -> int:
        return manhattan(current_node, goal)

    open_set: list[tuple[int, Coordinate]] = []
    heapq.heappush(open_set, (0, start))

    came_from: dict[Coordinate, Coordinate] = {}

    g_score = {start: 0}
    f_score = {start: heuristics(start, goal)}

    while open_set:
        _, current_node = heapq.heappop(open_set)

        if current_node == goal:
            return create_path(current_node, came_from)

        for d_row, d_column in DIRECTIONS:
            current_row, current_column = current_node

            neighbor_row, neighbor_column = (
                d_row + current_row,
                d_column + current_column,
            )

            if is_open(grid, neighbor_row, neighbor_column):
                tentative_g_score = g_score[current_node] + 1

                neighbor = (neighbor_row, neighbor_column)

                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current_node
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristics(neighbor, goal)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))

    return None


def move_group(
    grid: Grid, group: CoordinateGroup, d_row: int, d_column: int
) -> CoordinateGroup:
    new_positions: list[Coordinate] = []

    for row, column in group:
        new_row, new_column = d_row + row, d_column + column

        if is_open(grid, new_row, new_column):
            new_positions.append((new_row, new_column))
        else:
            new_positions.append((row, column))

    return tuple(new_positions)


def bfs(start: Coordinate, grid: Grid) -> dict[Coordinate, int]:
    distances: dict[Coordinate, int] = {start: 0}
    queue = deque([start])

    while queue:
        current_node = queue.popleft()
        current_row, current_column = current_node

        for d_row, d_column in DIRECTIONS:
            neighbor = (d_row + current_row, d_column + current_column)

            neighbor_row, neighbor_column = neighbor

            if neighbor in distances or not is_open(
                grid, neighbor_row, neighbor_column
            ):
                continue

            distances[neighbor] = distances[current_node] + 1
            queue.append(neighbor)

    return distances


def a_star_group(
    start: CoordinateGroup, goal: CoordinateGroup, grid: Grid
) -> list[CoordinateGroup] | None:
    distance_maps: list[dict[Coordinate, int]] = [
        bfs(shelter, grid) for shelter in goal
    ]

    def heuristics(current_node: CoordinateGroup, goal: CoordinateGroup) -> int:
        return max(
            distance_map[position]
            for distance_map, position in zip(distance_maps, current_node)
        )

    open_set: list[tuple[int, CoordinateGroup]] = []
    heapq.heappush(open_set, (0, start))

    came_from: dict[CoordinateGroup, CoordinateGroup] = {}

    g_score = {start: 0}
    f_score = {start: heuristics(start, goal)}

    while open_set:
        _, current_node = heapq.heappop(open_set)

        if current_node == goal:
            return create_path(current_node, came_from)

        for d_row, d_column in DIRECTIONS:
            neighbor = move_group(grid, current_node, d_row, d_column)

            tentative_g_score = g_score[current_node] + 1

            if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current_node
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + heuristics(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))

    return None


def travel_grids_all_robots_at_same_time(grids: list[Grid]) -> int:
    product = 1

    for grid in grids:
        start_positions = find_positions_of_char(grid, "@")
        goal_positions = find_positions_of_char(grid, "S")

        shortest_distance_pairs = get_shortest_distance_pairs(
            start_positions, goal_positions
        )

        start_all = tuple(start for start, _ in shortest_distance_pairs)
        goal_all = tuple(goal for _, goal in shortest_distance_pairs)

        path = a_star_group(start_all, goal_all, grid)

        assert path

        product *= len(path) - 1

    return product


def travel_grids_one_by_one_robot(grids: list[Grid]) -> int:
    product = 1

    for grid in grids:
        start_positions = find_positions_of_char(grid, "@")
        goal_positions = find_positions_of_char(grid, "S")

        shortest_distance_pairs = get_shortest_distance_pairs(
            start_positions, goal_positions
        )

        distances_total = 0

        for start, goal in shortest_distance_pairs:
            path = a_star(start, goal, grid)

            assert path

            distances_total += len(path) - 1

        product *= distances_total

    return product


def part1(data: str) -> int:
    grids = parse_grids(data)

    product = travel_grids_one_by_one_robot(grids)

    return product


def part2(data: str) -> int:
    grids = parse_grids(data)

    product = travel_grids_all_robots_at_same_time(grids)

    return product


print(part1(data))
print(part2(data))
