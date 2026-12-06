import sys
from collections import defaultdict, deque
from math import isqrt

CORNER_CONNECTIONS_COUNT = 2
TOTAL_ROTATIONS = 4
TARGETS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

data = sys.stdin.read().strip()


Lights = dict[int, set[int]]
Position = tuple[int, int]
Positions = dict[int, Position]
Grid = list[list[int]]


def parse_lights(data: str) -> Lights:
    lines = data.splitlines()

    lights: Lights = {}

    for line in lines:
        left, right = line.split("-")

        light, connected_lights = int(left), set(map(int, right.split(",")))

        lights[light] = connected_lights

    return lights


def get_all_connected_lights(lights: Lights) -> Lights:
    new_lights: Lights = defaultdict(set)

    for light, connected_lights in lights.items():
        new_lights[light].update(connected_lights)

        for connected_light in connected_lights:
            new_lights[connected_light].add(light)

    return new_lights


def bfs(lights: Lights, start: int) -> dict[int, int]:
    distances: dict[int, int] = {start: 0}
    queue = deque([start])

    while queue:
        light = queue.popleft()

        for connected_light in lights[light]:
            if connected_light in distances:
                continue

            distances[connected_light] = distances[light] + 1
            queue.append(connected_light)

    return distances


def find_first_corner(lights: Lights) -> int:
    for light, connected_lights in lights.items():
        if (len(connected_lights)) == CORNER_CONNECTIONS_COUNT:
            return light

    return -1


def find_same_row_other_corner(
    lights: Lights, distances: dict[int, int], target_distance: int
) -> int:
    for light, distance in distances.items():
        if (distance == target_distance) and len(
            lights[light]
        ) == CORNER_CONNECTIONS_COUNT:
            return light

    return -1


def get_rows_and_columns(lights: Lights) -> tuple[Positions, int]:
    n = isqrt(len(lights))

    first_corner = find_first_corner(lights)

    distances_from_first_corner = bfs(lights, first_corner)

    same_row_other_corner = find_same_row_other_corner(
        lights, distances_from_first_corner, n - 1
    )

    distances_from_second_corner = bfs(lights, same_row_other_corner)

    positions: Positions = {}

    for light in lights:
        distance_first_light, distance_second_light = (
            distances_from_first_corner[light],
            distances_from_second_corner[light],
        )

        column = (distance_first_light - distance_second_light + n - 1) // 2

        row = distance_first_light - column

        positions[light] = (row, column)

    return positions, n


def create_grid(positions: Positions, n: int) -> Grid:
    grid: Grid = [[0] * n for _ in range(n)]

    for light, (row, column) in positions.items():
        grid[row][column] = light

    return grid


def rotations(grid: Grid):
    for _ in range(TOTAL_ROTATIONS):
        yield grid
        grid = [list(row) for row in zip(*grid[::-1])]


def orientations(grid: Grid):
    yield from rotations(grid)
    yield from rotations([row[::-1] for row in grid])


def find_specific_light(grid: Grid, light: int) -> Position:
    for row in range(len(grid[0])):
        for column in range(len(grid[row])):
            if grid[row][column] == light:
                return (row, column)

    return (-1, -1)


def get_coord_of_2026(grid: Grid, n: int) -> str:
    for new_grid in orientations(grid):
        target_one_row, target_one_column = find_specific_light(new_grid, 1)

        delta_row, delta_column = (
            TARGETS[1][0] - target_one_row,
            TARGETS[1][1] - target_one_column,
        )

        def real_values(
            light: int, grid_r=new_grid, d_row=delta_row, d_col=delta_column
        ) -> Position:
            row, column = find_specific_light(grid_r, light)

            return (row + d_row, column + d_col)

        target_two = real_values(2)
        target_three = real_values(3)

        if target_two == TARGETS[2] and target_three == TARGETS[3]:
            row_2026, column_2026 = real_values(2026)

            return f"{row_2026},{column_2026}"

    return ""


def part1(data: str) -> int:
    lights = parse_lights(data)

    all_connected_lights = get_all_connected_lights(lights)

    positions, n = get_rows_and_columns(all_connected_lights)

    position_as_key = {position: light for light, position in positions.items()}

    return position_as_key[(n // 2), (n // 2)]


def part2(data: str) -> str:
    lights = parse_lights(data)

    all_connected_lights = get_all_connected_lights(lights)

    positions, n = get_rows_and_columns(all_connected_lights)

    grid = create_grid(positions, n)

    coords_of_2026 = get_coord_of_2026(grid, n)

    return coords_of_2026


print(part1(data))
print(part2(data))
