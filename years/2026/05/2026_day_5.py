from abc import abstractmethod, ABC
import re
from typing import Self
from queue import SimpleQueue


class Operation(ABC):
    @classmethod
    @abstractmethod
    def construct(cls, operation_text: str) -> Self | None:
        ...

    @abstractmethod
    def apply(self, value: int) -> int:
        ...


class AppendOperation(Operation):
    """
    [A]: When pressed, appends A to the displayed value.
    (If the displayed value was 0, it is replaced with A instead.)
    So, if the screen currently shows 0, pushing [3] once would change the value to 3,
    and pushing it a second time would change the value to 33.
    """

    a: int

    def __init__(self, a: int):
        self.a = a
        super().__init__()

    def __str__(self) -> str:
        return f"[{self.a}]"

    @classmethod
    def construct(cls, operation_text: str) -> Self | None:
        pattern = re.compile(r"\[([0-9]+)]")
        search = pattern.search(operation_text)
        if search is not None:
            return cls(a=int(search.groups()[0]))
        return None

    def apply(self, value: int) -> int:
        if value == 0:
            return self.a
        return (10 * value) + self.a


class MultiplyOperation(Operation):
    """
    [*A]: When pressed, multiplies the displayed value by A.
    If the screen currently shows 0, pushing [*11] once would leave the value as 0;
    if the screen currently shows 123, pushing [*11] would change the value to 1353.
    """

    a: int

    def __init__(self, a: int):
        self.a = a
        super().__init__()

    def __str__(self) -> str:
        return f"[*{self.a}]"

    @classmethod
    def construct(cls, operation_text: str) -> Self | None:
        pattern = re.compile(r"\[\*([0-9]+)]")
        search = pattern.search(operation_text)
        if search is not None:
            return cls(a=int(search.groups()[0]))
        return None

    def apply(self, value: int) -> int:
        return value * self.a


class DivideOperation(Operation):
    """
    [/A]: When pressed, divides the displayed value by A, rounded down.
    If the screen currently shows 118, pushing [/7] would change the value to 16;
    pushing [/7] again would change the value to 2.
    """

    a: int

    def __init__(self, a: int):
        assert a != 0, "Cannot divide by zero"
        self.a = a
        super().__init__()

    def __str__(self) -> str:
        return f"[/{self.a}]"

    @classmethod
    def construct(cls, operation_text: str) -> Self | None:
        pattern = re.compile(r"\[/([0-9]+)]")
        search = pattern.search(operation_text)
        if search is not None:
            return cls(a=int(search.groups()[0]))
        return None

    def apply(self, value: int) -> int:
        return value // self.a


class ReplaceNumberOperation(Operation):
    """
    [A->B]: When pressed, replaces all instances of A in the displayed value with B.
    If the screen currently shows 101, pushing [1->8] would change the value to 808.
    If the screen currently shows 0, pushing [0->8] would change the value to 8.
    """

    a: int
    b: int

    def __init__(self, a: int, b: int):
        self.a = a
        self.b = b
        super().__init__()

    def __str__(self) -> str:
        return f"[{self.a}->{self.b}]"

    @classmethod
    def construct(cls, operation_text: str) -> Self | None:
        pattern = re.compile(r"\[([0-9]+)->([0-9]+)]")
        search = pattern.search(operation_text)
        if search is not None:
            groups = search.groups()
            return cls(a=int(groups[0]), b=int(groups[1]))
        return None

    def apply(self, value: int) -> int:
        return int(str(value).replace(str(self.a), str(self.b)))


class OctalOperation(Operation):
    """
    [oct]: When pressed, replaces the displayed value with the digits of its octal representation.
    If the screen currently shows 123, pushing [oct] would change the value to 173;
    pushing [oct] a second time would change the value to 255.
    """

    @classmethod
    def construct(cls, operation_text: str) -> Self | None:
        return cls() if operation_text == "[oct]" else None

    def __str__(self) -> str:
        return "[oct]"

    def apply(self, value: int) -> int:
        return int(oct(value)[2:])


class BackspaceOperation(Operation):
    """
    [bksp]: When pressed, removes the rightmost digit of the displayed value.
    (If the displayed value only had one digit, the value becomes 0 instead.)
    If the screen currently shows 26, pushing [bksp] would change the value to 2;
    pushing [bksp] a second time would change the value to 0, and pushing [bksp] again would leave the value as 0.
    """

    @classmethod
    def construct(cls, operation_text: str) -> Self | None:
        return cls() if operation_text == "[bksp]" else None

    def __str__(self) -> str:
        return "[bksp]"

    def apply(self, value: int) -> int:
        return value // 10


def traverse_obtainable_numbers(operations: list[Operation], max_depth: int = 3, max_value: int = 9999) -> set[int]:
    frontier: SimpleQueue[int] = SimpleQueue()
    frontier.put(0)
    explored: dict[int, tuple[int, int, Operation]] = {}  # value -> depth, previous, operation

    def reconstruct(value: int) -> list[Operation]:
        traversed_operations = []
        curr = value
        while True:
            _, previous, traversed_operation = explored[curr]
            traversed_operations.append(traversed_operation)
            if previous == 0:
                break
            else:
                curr = previous
        return traversed_operations[::-1]

    while not frontier.empty():
        node = frontier.get()
        depth = explored[node][0] if node != 0 else 0
        if 0 < max_depth <= depth:
            continue
        for operation in operations:
            new_value = operation.apply(node)
            if 0 < new_value <= max_value and (new_value not in explored.keys() or explored[new_value][0] > depth):
                explored[new_value] = (depth + 1, node, operation)
                frontier.put(new_value)
    reconstructed = {key: "".join([str(op) for op in reconstruct(key)]) for key in sorted(explored.keys())}

    return set(explored.keys())


def puzzle(filename: str) -> tuple[int, int]:
    with open(filename, "r") as f:
        operation_texts = f.read().strip().split(" ")
    operations: list[Operation] = []
    for operation_text in operation_texts:
        for candidate in [
            AppendOperation,
            MultiplyOperation,
            DivideOperation,
            ReplaceNumberOperation,
            OctalOperation,
            BackspaceOperation,
        ]:
            operation = candidate.construct(operation_text=operation_text)
            if operation is not None:
                operations.append(operation)
                break

    part1 = sum(traverse_obtainable_numbers(operations=operations, max_depth=3))
    part2 = sum(traverse_obtainable_numbers(operations=operations, max_depth=-1))
    return part1, part2


if __name__ == "__main__":
    print(puzzle("example.txt"))
    print(puzzle("input.txt"))
