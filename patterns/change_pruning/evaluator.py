from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from operator import eq
from typing import Generic, TypeVar

T = TypeVar("T")
Read = Callable[[str], T]


@dataclass
class Entry(Generic[T]):
    value: T
    version: int = 1
    seen: dict[str, int] = field(default_factory=dict)
    users: set[str] = field(default_factory=set)
    dirty: bool = False


class Evaluator(Generic[T]):
    """Single-threaded. Use disjoint input and rule keys and immutable values."""

    def __init__(self, compute: Callable[[str, Read[T]], T],
                 equal: Callable[[T, T], bool] = eq):
        self.compute, self.equal = compute, equal
        self.graph: dict[str, Entry[T]] = {}
        self.active: set[str] = set()

    def set(self, key: str, value: T) -> None:
        if self.active:
            raise RuntimeError("update inputs between evaluations")
        node = self.graph.get(key)
        if node is None:
            self.graph[key] = Entry(value)
        elif not self.equal(node.value, value):
            node.value = value
            node.version += 1
            pending = list(node.users)
            while pending:
                user = self.graph[pending.pop()]
                if not user.dirty:
                    user.dirty = True
                    pending.extend(user.users)

    def read(self, key: str) -> T:
        node = self.graph.get(key)
        if node and not node.dirty:
            return node.value
        if key in self.active:
            raise ValueError(f"cycle at {key}")
        self.active.add(key)
        try:
            if node:
                for dep, version in node.seen.items():
                    self.read(dep)
                    if self.graph[dep].version != version:
                        break
                else:
                    node.dirty = False
                    return node.value

            seen: dict[str, int] = {}

            def get(dep: str) -> T:
                result = self.read(dep)
                seen[dep] = self.graph[dep].version
                return result

            value = self.compute(key, get)
            if node is None:
                node = self.graph[key] = Entry(value)
            elif not self.equal(node.value, value):
                node.value = value
                node.version += 1

            # Even equal results may now depend on different inputs.
            for dep in node.seen:
                self.graph[dep].users.discard(key)
            for dep in seen:
                self.graph[dep].users.add(key)
            node.seen, node.dirty = seen, False
            return node.value
        finally:
            self.active.remove(key)


# TODO: Dispatch compute(key, get) to your rules. Read all inputs via get.
# graph = Evaluator(compute)
# graph.set(input_key, initial)
# graph.read(target)
# graph.set(input_key, updated)
# graph.read(target)
