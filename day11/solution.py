import sys
from collections import defaultdict
from itertools import pairwise
from typing import Literal, cast

BIG_NUMBER = 10**18

data = sys.stdin.read().strip()

Comparison = Literal[">", "<"]
Condition = tuple[Literal["acc"], Comparison, int]
Instruction = tuple[int | Literal["acc"], str, int | Literal["acc"], Condition | None]
Range = tuple[int, int]
Segment = tuple[int, int, int]


def parse_instructions(data: str) -> list[Instruction]:
    lines = data.splitlines()

    instructions: list[Instruction] = []

    for line in lines:
        if "if" in line:
            _, _, first, symbol, second, _, _, comparison, right = line.split(" ")

            first = int(first) if first.removeprefix("-").isdigit() else "acc"
            second = int(second) if second.removeprefix("-").isdigit() else "acc"

            condition: Condition = ("acc", cast(Comparison, comparison), int(right))

            instructions.append((first, symbol, second, condition))
        else:
            _, _, first, symbol, second = line.split(" ")

            first = int(first) if first.removeprefix("-").isdigit() else "acc"
            second = int(second) if second.removeprefix("-").isdigit() else "acc"

            instructions.append((first, symbol, second, None))

    return instructions


def apply_symbol(symbol: str, first: int, second: int) -> int:
    match symbol:
        case "+":
            return first + second
        case "-":
            return first - second
        case _:
            return 0


def satisfies_condition(comparison: str, left: int, right: int) -> bool:
    match comparison:
        case ">":
            return left > right
        case "<":
            return left < right
        case _:
            return True


def apply_instructions(instructions: list[Instruction], initial_acc: int = 2026) -> int:
    acc = initial_acc

    for instruction in instructions:
        first, symbol, second, condition = instruction

        first = acc if first == "acc" else first
        second = acc if second == "acc" else second

        if condition is None:
            acc = apply_symbol(symbol, first, second)
        else:
            _, comparison, right = condition

            if not satisfies_condition(comparison, acc, right):
                continue

            acc = apply_symbol(symbol, first, second)

    return acc


def apply_instruction(instruction: Instruction, acc: int) -> int:
    first, symbol, second, _ = instruction

    first = acc if first == "acc" else first
    second = acc if second == "acc" else second

    return apply_symbol(symbol, first, second)


def check_range(low: int, high: int, instruction: Instruction) -> list[Range]:
    def get_range(low: int, high: int) -> Range:
        a = apply_instruction(instruction, low)
        b = apply_instruction(instruction, high)

        return (min(a, b), max(a, b))

    _, _, _, condition = instruction

    if condition is None:
        return [get_range(low, high)]

    _, comparison, right = condition

    match comparison:
        case "<":
            runs = (low, min(high, right - 1))
            skips = (max(low, right), high)
        case ">":
            runs = (max(low, right + 1), high)
            skips = (low, min(high, right))

    new_ranges: list[Range] = []

    if runs[0] <= runs[1]:
        new_ranges.append(get_range(*runs))

    if skips[0] <= skips[1]:
        new_ranges.append(skips)

    return new_ranges


def normalize(pieces: list[Segment]) -> list[Segment]:
    differences: dict[int, int] = defaultdict(int)

    for low, high, count in pieces:
        differences[low] += count
        differences[high + 1] -= count

    segments: list[Segment] = []
    running = 0
    points = sorted(differences)

    for start, next_start in pairwise(points):
        running += differences[start]

        if running == 0:
            continue

        end = next_start - 1

        if segments:
            previous_segment_start, previous_segment_end, previous_segment_count = (
                segments[-1]
            )

            if previous_segment_end == start - 1 and previous_segment_count == running:
                segments[-1] = (previous_segment_start, end, running)

        segments.append((start, end, running))

    return segments


def how_many_equal(instructions: list[Instruction], target: int = 2026) -> int:
    segments: list[Segment] = [(-BIG_NUMBER, BIG_NUMBER, 1)]

    for instruction in instructions:
        pieces: list[Segment] = []

        for low, high, count in segments:
            for new_low, new_high in check_range(low, high, instruction):
                pieces.append((new_low, new_high, count))

        segments = normalize(pieces)

    return sum(count for low, high, count in segments if low <= target <= high)


def part1(data: str) -> int:
    instructions = parse_instructions(data)

    accumulator_value = apply_instructions(instructions)

    return accumulator_value


def part2(data: str) -> int:
    instructions = parse_instructions(data)

    total = how_many_equal(instructions)

    return total


print(part1(data))
print(part2(data))
