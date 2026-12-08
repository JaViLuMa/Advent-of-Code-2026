import sys
from math import isqrt
from typing import TypedDict

data = sys.stdin.read().strip()


class Seed(TypedDict):
    seed: str
    start: int
    length: int


def parse_seed(data: str) -> Seed:
    lines = data.splitlines()

    seed: Seed = {"seed": "", "start": 0, "length": 0}

    for line in lines:
        if "Seed" in line:
            seed["seed"] = line.split(": ")[1]
            continue

        if "start" in line:
            seed["start"] = int(line.split(": ")[1])
            continue

        seed["length"] = int(line.split(": ")[1])

    return seed


def char_at_position(seed: str, position: int) -> str:
    seed_length = len(seed)

    while position >= seed_length:
        offset_from_seed_end = position - seed_length

        step = (1 + isqrt(1 + 8 * offset_from_seed_end)) // 2

        chunk_start = step * (step - 1) // 2

        offset_in_chunk = offset_from_seed_end - chunk_start

        source_end = 2 * step - 2

        position = source_end - offset_in_chunk

    return seed[position]


def get_password(seed: Seed) -> str:
    initial_seed, start, length = seed["seed"], seed["start"] - 1, seed["length"]

    password = ""

    for position in range(start, start + length):
        char = char_at_position(initial_seed, position)

        password += char

    return password


def part1(data: str) -> str:
    seed = parse_seed(data)

    password = get_password(seed)

    return password


def part2(data: str) -> str:
    seed = parse_seed(data)

    seed["start"] += 100_000_000_000_000

    password = get_password(seed)

    return password


print(part1(data))
print(part2(data))
