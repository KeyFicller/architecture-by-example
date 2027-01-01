from collections.abc import Callable, Mapping, Sequence
from typing import Optional, TypeVar

############ contract.py
K = TypeVar("K")
V = TypeVar("V")
# Bind one access scope. Omit absent keys and raise on failure.
FetchMany = Callable[[Sequence[K]], Mapping[K, V]]


############ loader.py
def load(keys: Sequence[K], limit: int, fetch_many: FetchMany[K, V]) -> list[Optional[V]]:
    if limit < 1:
        raise ValueError("limit must be positive")

    unique = list(dict.fromkeys(keys))
    found: dict[K, V] = {}
    for start in range(0, len(unique), limit):
        batch = unique[start:start + limit]
        found.update(fetch_many(batch))

    return [found.get(key) for key in keys]
