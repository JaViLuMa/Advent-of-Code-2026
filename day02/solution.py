import sys

data = sys.stdin.read().strip()

ROBOTS_WAYPOINT = ["r", "o", "y", "g", "b", "v"]
MAX_TRAVEL_BETWEEN_SAME_WAYPOINT = 6
NEXT_OFFSET = 5


def travel(program: list[str]) -> int:
    pointer_waypoint = 0
    pointer_program = 0
    current_distance = 0
    max_waypoint_length = len(ROBOTS_WAYPOINT)
    max_program_length = len(program)
    sum_of_distance = 0

    while max_program_length != pointer_program:
        pointer_waypoint += 1
        current_distance += 1

        if (
            ROBOTS_WAYPOINT[pointer_waypoint % max_waypoint_length]
            == program[pointer_program]
        ):
            pointer_program += 1
            sum_of_distance += current_distance
            current_distance = 0

    return sum_of_distance


def count_programs(program: list[str]) -> dict[str, int]:
    instructions_counter: dict[str, int] = {}

    for instruction in program:
        instructions_counter[instruction] = instructions_counter.get(instruction, 0) + 1

    return instructions_counter


def count_travel(instructions_counter: dict[str, int]) -> int:
    order = ROBOTS_WAYPOINT[:1] + ROBOTS_WAYPOINT[:0:-1]

    total_travel = 0
    counts_that_are_zero = 0

    for index, waypoint in enumerate(order):
        count = instructions_counter.get(waypoint, 0)

        if count == 0:
            counts_that_are_zero += 1
        else:
            total_travel += (
                (NEXT_OFFSET if index != 0 else MAX_TRAVEL_BETWEEN_SAME_WAYPOINT)
                - counts_that_are_zero
            ) + ((count - 1) * MAX_TRAVEL_BETWEEN_SAME_WAYPOINT)

            counts_that_are_zero = 0

    return total_travel


def part1(data: str) -> int:
    program = list(data)

    distance_traveled = travel(program)

    return distance_traveled


def part2(data: str) -> int:
    program = list(data)

    instructions_counter = count_programs(program)

    total_travel = count_travel(instructions_counter)

    return total_travel


print(part1(data))
print(part2(data))
