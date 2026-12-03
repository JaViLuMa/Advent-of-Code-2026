import sys
from itertools import combinations

Point = tuple[int, int]
Points = list[Point]

data = sys.stdin.read().strip()


def parse_grid(data: str) -> list[list[str]]:
    lines = data.splitlines()

    grid: list[list[str]] = []

    for line in lines:
        grid.append(list(line.strip()))

    return grid


def parse_points(data: str) -> Points:
    grid = parse_grid(data)

    points: Points = []

    for row in range(len(grid[0])):
        for col in range(len(grid[row])):
            if grid[row][col] == "#":
                points.append((row, col))

    return points


def get_squares(points: Points) -> int:
    squares = 0

    for index, (row_1, col_1) in enumerate(points):
        for row_2, col_2 in points[index + 1 :]:
            if (
                row_2 > row_1
                and col_2 > col_1
                and (row_2 - row_1) == (col_2 - col_1)
                and (row_1, col_2) in points
                and (row_2, col_1) in points
            ):
                squares += 1

    return squares


def get_also_tilted_squares(points: Points) -> int:
    squares = 0

    for (row_1, col_1), (row_2, col_2) in combinations(points, 2):
        row_center, col_center = row_1 + row_2, col_1 + col_2
        diag_row, diag_col = row_2 - row_1, col_2 - col_1

        if (row_center - diag_col) % 2 or (col_center + diag_row) % 2:
            continue

        point_3 = ((row_center - diag_col) // 2, (col_center + diag_row) // 2)
        point_4 = ((row_center + diag_col) // 2, (col_center - diag_row) // 2)

        if point_3 in points and point_4 in points:
            squares += 1

    return squares // 2


def part1(data: str) -> int:
    points = parse_points(data)

    squares = get_squares(points)

    return squares


def part2(data: str) -> int:
    points = parse_points(data)

    squares = get_also_tilted_squares(points)

    return squares


print(part1(data))
print(part2(data))
