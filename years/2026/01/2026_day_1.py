from functools import reduce
from collections import defaultdict


def prod(nums: list[int], count: int) -> int:
    return reduce(lambda a, b: a * b, nums[0:count])


def puzzle(filename: str) -> tuple[int, int]:
    with open(filename, "r") as f:
        lines = f.readlines()
        num_to_count = defaultdict(int)
        for line in lines:
            num_to_count[int(line)] += 1
        nums_sorted_by_frequency = sorted(num_to_count.keys(), key=lambda x: -num_to_count[x])
        return prod(nums_sorted_by_frequency, 3), prod(nums_sorted_by_frequency[::-1], 3)


if __name__ == "__main__":
    print(puzzle("example.txt"))
    print(puzzle("input.txt"))
