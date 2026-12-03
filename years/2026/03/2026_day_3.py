from collections import defaultdict
from typing import Callable, Iterable, TypeAlias


Point: TypeAlias = tuple[int, int]
SquareCollection: TypeAlias = set[frozenset[Point, Point, Point, Point]]
CandidateGenerator: TypeAlias = Callable[[Point, int], Iterable[Point]]


def puzzle(filename: str) -> tuple[int, int]:
    with open(filename, "r") as f:
        tree_set: set[Point] = set()
        lines = f.readlines()
        y_by_x = defaultdict(list)
        for y, line in enumerate(lines):
            for x, char in enumerate(line):
                if char == "#":
                    tree_set.add((x, y))
                    y_by_x[x].append(y)

    sorted_x = sorted(y_by_x.keys())

    def get_part1_top_right_candidates(point: Point, i: int) -> Iterable[Point]:
        for x_end in sorted_x[i+1:]:
            yield (x_end, point[1])

    def get_part2_top_right_candidates(point: Point, i: int) -> Iterable[Point]:
        for x_end in sorted_x[i+1:]:
            for y in y_by_x[x_end]:
                yield (x_end, y)

    def count_squares(get_top_right_candidates: CandidateGenerator) -> SquareCollection:
        squares: SquareCollection = set()

        def check_and_record_square(top_left: Point, top_right: Point, bottom_left: Point, bottom_right: Point) -> None:
            if (
                top_left in tree_set
                and top_right in tree_set
                and bottom_left in tree_set
                and bottom_right in tree_set
            ):
                squares.add(frozenset((top_left, top_right, bottom_left, bottom_right)))

        for i, x_start in enumerate(sorted_x):
            for y in y_by_x[x_start]:
                top_left = (x_start, y)
                for top_right in get_top_right_candidates(top_left, i):
                    x_delta = top_right[0] - x_start
                    y_delta = top_right[1] - y
                    check_and_record_square(
                        top_left,
                        top_right,
                        ((top_left[0] - y_delta), (top_left[1] + x_delta)),
                        ((top_right[0] - y_delta), (top_right[1] + x_delta)),
                    )
        return squares

    part1 = count_squares(get_part1_top_right_candidates)
    part2 = count_squares(get_part2_top_right_candidates)
    return len(part1), len(part2)


if __name__ == "__main__":
    print(puzzle("example.txt"))
    print(puzzle("input.txt"))
