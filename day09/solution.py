import sys

DIRECTIONS = {"R": (0, 1), "L": (0, -1), "U": (-1, 0), "D": (1, 0)}
OPPOSITES = {"U": "D", "D": "U", "L": "R", "R": "L"}
SHAPES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
SHAPE_VALUES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

data = sys.stdin.read().strip()

Mainboard = list[list[str]]
Coordinates = tuple[int, int]


def parse_mainboard(data: str) -> Mainboard:
    lines = data.splitlines()

    mainboard = [list(line) for line in lines]

    return mainboard


def out_of_bounds(mainboard: Mainboard, row: int, column: int) -> bool:
    row_length = len(mainboard)
    column_length = len(mainboard[0])

    return bool(row >= row_length or row < 0 or column >= column_length or column < 0)


def check_neighbors(mainboard: Mainboard, row: int, column: int) -> list[str]:
    valid, invalid = set[str](), set[str]()

    for direction, (d_row, d_column) in DIRECTIONS.items():
        row_next, column_next = d_row + row, d_column + column

        if (
            out_of_bounds(mainboard, row_next, column_next)
            or mainboard[row_next][column_next] == "#"
        ):
            invalid.add(direction)
            continue

        trace = mainboard[row_next][column_next]

        if trace in SHAPES:
            if OPPOSITES[direction] in SHAPES[trace]:
                valid.add(direction)
            else:
                invalid.add(direction)

    valid_shapes: list[str] = []

    for shape, shape_directions in SHAPES.items():
        directions = set(shape_directions)

        if valid <= directions and not (invalid & directions):
            valid_shapes.append(shape)

    return valid_shapes


def add_traces(mainboard, part_2=False) -> Mainboard | None:
    changed = True

    while changed:
        changed = False

        for row in range(len(mainboard)):
            for column in range(len(mainboard[row])):
                if mainboard[row][column] != ".":
                    continue

                valid_shapes = check_neighbors(mainboard, row, column)

                if part_2 and len(valid_shapes) == 0:
                    return None

                if len(valid_shapes) != 1:
                    continue

                mainboard[row][column] = valid_shapes[0]
                changed = True

    return mainboard


def walk(
    mainboard: Mainboard, start_row: int, start_column: int, seen: set[Coordinates]
) -> int | None:
    previous: Coordinates | None = None
    row = start_row
    column = start_column

    length = 0

    while True:
        seen.add((row, column))
        length += 1

        current_trace = mainboard[row][column]

        next_row, next_column = row, column

        for direction in SHAPES[current_trace]:
            d_row, d_column = DIRECTIONS[direction]

            next_row, next_column = d_row + row, d_column + column

            if (next_row, next_column) != previous:
                break

        previous = (row, column)
        row, column = next_row, next_column

        if (row, column) == (start_row, start_column):
            return length

        if mainboard[row][column] not in SHAPES:
            return None


def count_non_wall_traces(mainboard: Mainboard) -> int:
    total_non_wall_traces = 0

    for row in range(len(mainboard)):
        for column in range(len(mainboard[row])):
            if mainboard[row][column] == "#":
                continue

            total_non_wall_traces += 1

    return total_non_wall_traces


def has_small_loop(mainboard: Mainboard) -> bool:
    total_non_wall_traces = count_non_wall_traces(mainboard)

    seen = set[Coordinates]()

    for row in range(len(mainboard)):
        for column in range(len(mainboard[row])):
            trace = mainboard[row][column]

            if (row, column) in seen or trace not in SHAPES:
                continue

            loop_length = walk(mainboard, row, column, seen)

            if loop_length is not None and loop_length < total_non_wall_traces:
                return True

    return False


def create_loop(mainboard: Mainboard) -> Mainboard | None:
    new_mainboard = add_traces(mainboard)

    if not new_mainboard or has_small_loop(new_mainboard):
        return None

    dot_spot: Coordinates | None = None
    least_amount_of_valid_shapes: list[str] = []

    for row in range(len(new_mainboard)):
        for column in range(len(new_mainboard[row])):
            if new_mainboard[row][column] != ".":
                continue

            valid_shapes = check_neighbors(new_mainboard, row, column)

            if dot_spot is None or len(valid_shapes) < len(
                least_amount_of_valid_shapes
            ):
                dot_spot = (row, column)
                least_amount_of_valid_shapes = valid_shapes

    if dot_spot is None:
        return new_mainboard

    dot_row, dot_column = dot_spot

    for shape in least_amount_of_valid_shapes:
        copy_of_mainboard = [row[:] for row in new_mainboard]
        copy_of_mainboard[dot_row][dot_column] = shape

        new_loop_mainboard = create_loop(copy_of_mainboard)

        if new_loop_mainboard is not None:
            return new_loop_mainboard

    return None


def get_print_time(mainboard: Mainboard) -> int:
    print_time = 0

    for row in range(len(mainboard)):
        for column in range(len(mainboard[row])):
            trace = mainboard[row][column]

            if trace in (".", "#"):
                continue

            print_time += (1 + row + (column * 1000)) * SHAPE_VALUES[trace]

    return print_time


def part1(data: str) -> int:
    mainboard = parse_mainboard(data)

    partially_complete_mainboard = add_traces(mainboard)

    assert partially_complete_mainboard

    print_time = get_print_time(partially_complete_mainboard)

    return print_time


def part2(data: str) -> int:
    mainboard = parse_mainboard(data)

    fully_complete_mainboard = create_loop(mainboard)

    assert fully_complete_mainboard

    print_time = get_print_time(fully_complete_mainboard)

    return print_time


print(part1(data))
print(part2(data))
