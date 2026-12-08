from collections import defaultdict
from typing import Iterable, TypeAlias


Point: TypeAlias = tuple[int, int]
Matrix: TypeAlias = list[list[int | float]]


def parse(lines: list[str]) -> dict[int, set[int]]:
    node_map: dict[int, set[int]] = defaultdict(set)
    for line in lines:
        split_line = line.split("-")
        source = int(split_line[0])
        targets = {int(target) for target in split_line[1].split(",")}
        node_map[source] |= targets
        for target in targets:
            node_map[target].add(source)
    return node_map


def generate_deltas() -> Iterable[tuple[int, int]]:
    while True:
        yield 1, 0
        yield 0, 1
        yield -1, 0
        yield 0, -1


def walk(node_map: dict[int, set[int]]) -> tuple[dict[int, tuple[int, int]], int]:
    corner = min([key for key, value in node_map.items() if len(value) == 2])  # taking the min for determinism
    seen: set[int] = {corner}
    seen_list: list[int] = []

    def check_node_unseen_neighbour_count(source: int, target: int, neighbour_count: int) -> bool:
        return len(node_map[target] - seen - {source}) == neighbour_count and len(node_map[target] & (set(seen_list[-3:]) | {source})) == 1

    def is_corner(value: int, from_: int) -> bool:
        return check_node_unseen_neighbour_count(from_, value, 1)

    def is_edge(value: int, from_: int) -> bool:
        return check_node_unseen_neighbour_count(from_, value, 2)

    def get_candidate(node: int) -> tuple[int | None, bool]:
        corner_neighbours = [neighbour for neighbour in node_map[node] if neighbour not in seen and is_corner(neighbour, node)]
        edge_neighbours = [neighbour for neighbour in node_map[node] if neighbour not in seen and is_edge(neighbour, node)]
        if corner_neighbours:
            return min(corner_neighbours), True  # determinism again
        if edge_neighbours:
            return min(edge_neighbours), False
        return None, False

    curr = corner
    pos = (0, 0)
    generator = generate_deltas()
    delta = next(generator)
    unfolded_map: dict[int, tuple[int, int]] = {curr: pos}
    while len(node_map) > len(seen):
        candidate, candidate_is_corner = get_candidate(curr)
        if candidate is not None:
            seen.add(candidate)
            seen_list.append(candidate)
            candidate_pos = (pos[0] + delta[0], pos[1] + delta[1])
            curr = candidate
            pos = candidate_pos
            unfolded_map[candidate] = candidate_pos
            if candidate_is_corner:
                delta = next(generator)
        else:
            return unfolded_map, (node_map[curr] - seen).pop()

    raise Exception("??")


def determinant_2(a: int, b: int, c: int, d: int) -> int:
    return a * d - b * c


def determinant_3(m: Matrix) -> int | float:
    assert len(m) == 3 and len(m[0]) == 3
    return (
        m[0][0] * determinant_2(m[1][1], m[1][2], m[2][1], m[2][2])
        - m[0][1] * determinant_2(m[1][0], m[1][2], m[2][0], m[2][2])
        + m[0][2] * determinant_2(m[1][0], m[1][1], m[2][0], m[2][1])
    )


def invert(matrix: Matrix) -> Matrix:
    assert len(matrix) == 3 and len(matrix[0]) == 3
    det = determinant_3(matrix)
    result: Matrix = [
        [
            (
                -1
                if (i % 2 == 0 or j % 2 == 0) and not (i % 2 == 0 and j % 2 == 0)
                else 1
            ) * determinant_2(
                *[
                    matrix[i_][j_]
                    for i_ in range(len(matrix))
                    for j_ in range(len(matrix[0]))
                    if i != i_ and j != j_
                ]
            ) / det
            for i in range(len(matrix))
        ]
        for j in range(len(matrix[0]))
    ]
    return result


def multiply(a: Matrix, b: Matrix) -> Matrix:
    assert len(a[0]) == len(b), "incompatible matrix multiplication dimensions"
    return [
        [
            sum([a[i][k] * b[k][j] for k in range(len(b))])
            for j in range(len(b[0]))
        ]
        for i in range(len(a))
    ]


def compute(points: list[tuple[Point, Point]], target: Point) -> Point:
    A: Matrix = []
    x_prime: Matrix = []
    for source, dest in points:
        A.append([source[0], source[1], 1])
        x_prime.append([dest[0], dest[1]])
    result = multiply(
        [[target[0], target[1], 1]],
        multiply(invert(A), x_prime)
    )
    return round(result[0][0]), round(result[0][1])


def puzzle(filename: str, point_mapping: dict[int, Point], target: int) -> tuple[int, str]:
    with open(filename, "r") as f:
        node_map = parse(f.readlines())

    unfolded_map, part1 = walk(node_map)
    part2 = compute([
        (unfolded_map[key], value)
        for key, value in point_mapping.items()
    ], unfolded_map[target])

    return part1, f"{part2[0]},{part2[1]}"


if __name__ == "__main__":
    print(
        puzzle(
            "example.txt",
            {
                1: (11, 20),
                2: (10, 22),
                3: (12, 20),
            },
            7
        ),

    )
    print(
        puzzle(
            "input.txt",
            {
                1: (47, 30),
                2: (29, 59),
                3: (56, 35),
            },
            2026
        )
    )
