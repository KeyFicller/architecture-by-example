from __future__ import annotations

from collections.abc import Callable
from operator import eq
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class Node(Generic[T]):
    def __init__(self, equal: Callable[[T, T], bool] = eq):
        self._equal = equal
        self._version = 0
        self._value: T

    def _commit(self, result: T) -> None:
        if not self._version or not self._equal(self._value, result):
            self._value = result
            self._version += 1

    def _resolve(self, visited: set[Node[Any]]) -> None:
        pass  # Inputs already hold their current value.

    def read(self) -> T:
        self._resolve(set())
        return self._value


class Input(Node[T]):
    def __init__(self, value: T, equal: Callable[[T, T], bool] = eq):
        super().__init__(equal)
        self.set(value)

    def set(self, value: T) -> None:
        self._commit(value)


class Derived(Node[T]):
    def __init__(self, compute: Callable[..., T], *inputs: Node[Any],
                 equal: Callable[[T, T], bool] = eq):
        super().__init__(equal)
        self._inputs = inputs
        self._compute = compute
        self._seen: tuple[int, ...] | None = None

    def _resolve(self, visited: set[Node[Any]]) -> None:
        if self in visited:
            return
        for node in self._inputs:
            node._resolve(visited)

        visited.add(self)
        versions = tuple(node._version for node in self._inputs)
        if versions == self._seen:
            return

        self._commit(self._compute(*(n._value for n in self._inputs)))
        self._seen = versions


# TODO: Supply immutable inputs and pure functions for your graph.
# source = Input(initial)
# left = Derived(compute_left, source)
# right = Derived(compute_right, source)
# merged = Derived(merge, left, right)
# output = Derived(finish, merged)
# output.read()
# source.set(updated)
# output.read()
