import sys
from math import prod

data = sys.stdin.read()


def parse_numbers(data: str) -> list[int]:
    lines = data.splitlines()

    return list(map(int, lines))


def count_numbers(numbers: list[int]) -> dict[int, int]:
    numbers_counter: dict[int, int] = {}

    for number in numbers:
        numbers_counter[number] = numbers_counter.get(number, 0) + 1

    return numbers_counter


def transform_numbers(data: str) -> dict[int, int]:
    numbers = parse_numbers(data)

    numbers_counter = count_numbers(numbers)

    return numbers_counter


def frequency(numbers_counter: dict[int, int], n: int, reverse=True) -> list[int]:
    sort_numbers = sorted(
        numbers_counter, key=lambda x: numbers_counter[x], reverse=reverse
    )

    return sort_numbers[:n]


def part1(data: str) -> int:
    numbers_counter = transform_numbers(data)

    most_frequent_numbers = frequency(numbers_counter, 3)

    multiplied = prod(most_frequent_numbers)

    return multiplied


def part2(data: str) -> int:
    numbers_counter = transform_numbers(data)

    lease_frequent_numbers = frequency(numbers_counter, 3, False)

    multiplied = prod(lease_frequent_numbers)

    return multiplied


print(part1(data))
print(part2(data))
