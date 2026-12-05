import sys

MAX_FOUR_DIGIT_NUM = 9999

data = sys.stdin.read().strip()

ButtonAction = tuple[None | int, None | str | int]


def create_button_action(button: str) -> ButtonAction:
    if button == "oct" or button == "bksp":
        return (None, button)

    if "->" in button:
        left_number, right_number = list(map(int, button.split("->")))

        return (left_number, right_number)

    if button.isalnum():
        return (int(button), None)

    mul_or_div, number = button[0], int(button[1:])

    return (number, mul_or_div)


def parse_buttons(data: str) -> list[ButtonAction]:
    buttons = [create_button_action(button.strip("[]")) for button in data.split(" ")]

    return buttons


def press(current_number: int, button: ButtonAction) -> int:
    number, action = button

    if action is None:
        return int(str(current_number) + str(number))

    if type(action) is int:
        return int(str(current_number).replace(str(number), str(action)))

    if number is not None and action == "*":
        return current_number * number

    if number is not None and action == "/":
        return current_number // number

    if action == "bksp":
        return current_number // 10

    return int(oct(current_number)[2:])


def press_with_limit(current_number: int, button: ButtonAction, part_2: bool) -> int:
    new_number = press(current_number, button)

    if part_2 and new_number > MAX_FOUR_DIGIT_NUM:
        return current_number

    return new_number


def apply_buttons(
    buttons: list[ButtonAction], max_presses: int | None = None, part_2=False
) -> int:
    seen = {0}
    frontier = {0}
    presses = 0

    while frontier and (max_presses is None or presses < max_presses):
        frontier = {
            press_with_limit(current_number, button, part_2)
            for current_number in frontier
            for button in buttons
        } - seen
        seen |= frontier
        presses += 1

    return sum(seen)


def part1(data: str) -> int:
    buttons = parse_buttons(data)

    total_value = apply_buttons(buttons, 3)

    return total_value


def part2(data: str) -> int:
    buttons = parse_buttons(data)

    total_value = apply_buttons(buttons, part_2=True)

    return total_value


print(part1(data))
print(part2(data))
