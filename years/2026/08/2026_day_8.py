import math
import re


def generate_suffix(password: str, step: int) -> str:
    return password[step-1:step*2-1][::-1]


def simulate(seed: str, target_length: int, start: int = 0) -> str:
    simulated = seed
    step = start
    while len(simulated) <= target_length:
        step += 1
        suffix = generate_suffix(simulated, step)
        simulated += suffix
    return simulated


def generate_password(seed: str, password_start: int, password_length: int) -> str:
    k = math.floor(1 / 2 * (-1 + math.sqrt(1 - 8 * len(seed) + 8 * password_start)))
    effective_index = int(k * (k + 1) / 2 + len(seed))
    a = simulate(seed, 2 * k, 0)
    b1 = generate_suffix(a, k)
    b2 = generate_suffix(a, k + 1)
    password = (b1 + b2)[password_start - effective_index + len(b1) - 1:password_start - effective_index + password_length + len(b1) - 1]
    return password


def puzzle(filename: str) -> tuple[str, str]:
    with open(filename, "r") as f:
        contents = f.read()
        groups = re.search(r"Seed: (\w+)\nPassword start: (\d+)\nPassword length: (\d+)", contents).groups()
        seed = groups[0]
        password_start = int(groups[1])
        password_length = int(groups[2])

    part1 = generate_password(seed, password_start, password_length)
    part2 = generate_password(seed, password_start + 100000000000000, password_length)
    return part1, part2


if __name__ == "__main__":
    print(puzzle("example.txt"))
    print(puzzle("input.txt"))
