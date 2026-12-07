import sys
from enum import StrEnum
from typing import TypedDict

import z3

data = sys.stdin.read().strip()


class State(StrEnum):
    AT = "at"
    FROM = "from"
    BETWEEN = "between"


class Instruction(TypedDict):
    state: State
    coords: tuple[int, ...]
    deps: list[str]


InstructionsList = list[tuple[str, Instruction]]
Instructions = dict[str, Instruction]
Locations = dict[str, tuple[int, int]]
Constant = tuple[z3.ArithRef, z3.ArithRef]
Constants = dict[str, Constant]


def parse_instructions(data: str) -> InstructionsList:
    lines = data.splitlines()

    instructions: InstructionsList = []

    for line in lines:
        point, rest = line.split(" is ")

        if State.AT in rest:
            instruction: Instruction = {
                "state": State.AT,
                "coords": tuple(map(int, rest.split(" ")[1].split(","))),
                "deps": [],
            }
        elif State.FROM in rest:
            coords, from_point = rest.split(" from ")

            instruction = {
                "state": State.FROM,
                "coords": tuple(map(int, coords.split(","))),
                "deps": [from_point],
            }
        else:
            split_rest = rest.split(" ")

            first_point, second_point = split_rest[1], split_rest[3]

            instruction = {
                "state": State.BETWEEN,
                "coords": (),
                "deps": [first_point, second_point],
            }

        instructions.append((point, instruction))

    return instructions


def travel(instructions: Instructions, memo: Locations, goal: str) -> tuple[int, int]:
    if goal in memo:
        return memo[goal]

    instruction = instructions[goal]

    match instruction["state"]:
        case State.AT:
            x, y = instruction["coords"]

            result: tuple[int, int] = (x, y)
        case State.FROM:
            from_point = instruction["deps"][0]
            x_offset, y_offset = instruction["coords"]

            x, y = travel(instructions, memo, from_point)

            result = (x + x_offset, y + y_offset)
        case State.BETWEEN:
            first_point, second_point = instruction["deps"]

            x_first, y_first = travel(instructions, memo, first_point)
            x_second, y_second = travel(instructions, memo, second_point)

            x = (x_first + x_second) // 2
            y = (y_first + y_second) // 2

            result = (x, y)

    memo[goal] = result

    return result


def check_if_in_constants(constants: Constants, point: str) -> Constant:
    if point not in constants:
        constants[point] = (z3.Real(f"{point}_x"), z3.Real(f"{point}_y"))

    return constants[point]


def populate_constants_and_add_equations(
    instructions: InstructionsList, solver: z3.Solver
):
    constants: Constants = {}

    for point, instruction in instructions:
        match instruction["state"]:
            case State.AT:
                x_point, y_point = instruction["coords"]

                x, y = check_if_in_constants(constants, point)

                solver.add(x == x_point)
                solver.add(y == y_point)
            case State.FROM:
                from_point = instruction["deps"][0]

                x_offset, y_offset = instruction["coords"]

                x, y = check_if_in_constants(constants, point)
                x_from, y_from = check_if_in_constants(constants, from_point)

                solver.add(x == x_from + x_offset)
                solver.add(y == y_from + y_offset)
            case State.BETWEEN:
                first_point, second_point = instruction["deps"]

                x, y = check_if_in_constants(constants, point)
                x_first, y_first = check_if_in_constants(constants, first_point)
                x_second, y_second = check_if_in_constants(constants, second_point)

                solver.add(2 * x == (x_first + x_second))
                solver.add(2 * y == (y_first + y_second))

    return constants


def solve_for_X(instructions: InstructionsList) -> str:
    solver = z3.Solver()

    constants = populate_constants_and_add_equations(instructions, solver)

    if solver.check() != z3.sat:
        return "No solution"

    model = solver.model()

    x_X, y_X = check_if_in_constants(constants, "X")

    x, y = model.evaluate(x_X), model.evaluate(y_X)

    return f"{x},{y}"


def part1(data: str) -> str:
    instructions = dict(parse_instructions(data))

    x_shovel, y_shovel = travel(instructions, {}, "SHOVEL")

    return f"{x_shovel},{y_shovel}"


def part2(data: str) -> str:
    instructions = parse_instructions(data)

    x_coords = solve_for_X(instructions)

    return x_coords


print(part1(data))
print(part2(data))
