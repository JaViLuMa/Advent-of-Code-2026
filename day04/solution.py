import sys

Two_D_List = list[list[str]]

data = sys.stdin.read().strip()


def parse_barcodes(data: str) -> Two_D_List:
    lines = data.splitlines()

    barcodes: Two_D_List = []

    for line in lines:
        barcodes.append(list(line.strip()))

    return barcodes


def parse_as_single_barcode(data: str) -> list[str]:
    lines = data.splitlines()

    large_string = ""

    for line in lines:
        large_string += line.strip()

    return list(large_string)


def chunk(lst: list[str], size: int) -> Two_D_List:
    chunks: Two_D_List = []

    for i in range(0, len(lst), size):
        new_chunk = lst[i : i + size]

        if len(new_chunk) < size:
            new_chunk = new_chunk + ["?" for j in range(size - len(new_chunk))]

        chunks.append(new_chunk)

    return chunks


def construct_columns(chunks: Two_D_List) -> Two_D_List:
    columns = [list(column) for column in zip(*chunks)]

    return columns


def compare_columns(chunks: Two_D_List) -> bool:
    columns = construct_columns(chunks)

    for column in columns:
        unique_elements = len(set(column) - {"?"})

        if unique_elements > 1:
            return False

    return True


def get_of_amount_of_instructions(barcodes: Two_D_List) -> int:
    instructions = 0

    for barcode in barcodes:
        p = 0

        while True:
            p += 1

            chunked_barcode = chunk(barcode, p)

            if compare_columns(chunked_barcode):
                instructions += p
                break

    return instructions


def part1(data: str) -> int:
    barcodes = parse_barcodes(data)

    amount_of_instruction = get_of_amount_of_instructions(barcodes)

    return amount_of_instruction


def part2(data: str) -> int:
    barcode = parse_as_single_barcode(data)

    amount_of_instructions = get_of_amount_of_instructions([barcode])

    return amount_of_instructions


print(part1(data))
print(part2(data))
