def calculate_min_instructions(barcode: str) -> int:
    for i in range(1, len(barcode)):
        prefix = barcode[:i]
        matched = barcode
        try:
            for j in range(i, len(barcode)):
                prefix_index = j % len(prefix)
                prefix_char = prefix[prefix_index]
                barcode_char = matched[j]

                if prefix_char == "?" and barcode_char == "?":
                    continue
                elif prefix_char == "?" and barcode_char != "?":
                    prefix = f"{(prefix[:prefix_index])}{barcode_char}{prefix[prefix_index + 1:]}"
                    continue
                elif prefix_char != "?" and barcode_char == "?":
                    matched = f"{(matched[:j])}{prefix_char}{matched[j + 1:]}"
                    continue
                elif prefix_char != "?" and barcode_char != "?":
                    assert prefix_char == barcode_char, "hard break"
            return len(prefix)
        except AssertionError:
            continue
    return len(barcode)


def puzzle(filename: str) -> tuple[int, int]:
    with open(filename, "r") as f:
        barcodes: list[str] = [line.strip() for line in f.readlines()]

    part1 = sum([calculate_min_instructions(barcode) for barcode in barcodes])
    part2 = calculate_min_instructions("".join(barcodes))
    return part1, part2


if __name__ == "__main__":
    print(puzzle("example.txt"))
    print(puzzle("input.txt"))
