from collections import defaultdict


WAYPOINTS = ["r", "o", "y", "g", "b", "v"]
WAYPOINTS_MAP = {char: index for index, char in enumerate(WAYPOINTS, start=1)}


def dist(start: str, end: str) -> int:
    """
    "r" -> "o" = 1
    "r" -> "y" = 2
    "b" -> "o" = 3 (wrap)
        inputs: 4, 1
    "b" -> "r" = 2 (wrap)
        inputs: 4, 0
    "r" -> "r" = 6 (wrap)
    """
    if start == end:
        return len(WAYPOINTS_MAP)  # bit hacky but w/e
    return (WAYPOINTS_MAP[end] + len(WAYPOINTS_MAP) - WAYPOINTS_MAP[start]) % len(WAYPOINTS_MAP)


def walk(program: str) -> int:
    tot = 0
    pos: str = WAYPOINTS[0]
    for instruction in program:
        tot += dist(pos, instruction)
        pos = instruction
    return tot


def construct_optimal_program(program: str) -> str:
    instruction_count = defaultdict(int)
    for instruction in program:
        instruction_count[instruction] += 1
    return "".join(
        [
            man
            for waypoint in [WAYPOINTS[0], *WAYPOINTS[1:][::-1]]
            for man in [waypoint] * instruction_count[waypoint]
            if waypoint in instruction_count.keys()
        ]
    )


def puzzle(filename: str) -> tuple[int, int]:
    with open(filename, "r") as f:
        program = f.read().strip()
        part1 = walk(program)
        part2 = walk(construct_optimal_program(program))
        return part1, part2


if __name__ == "__main__":
    print(puzzle("example.txt"))
    print(puzzle("input.txt"))
