from collections.abc import Callable, Collection
from dataclasses import dataclass
from typing import TypeVar

Key = TypeVar("Key")
State = TypeVar("State")


def make_query(load: Callable[[Key], State],
               policy: Callable[[State], bool]) -> Callable[[Key], bool]:
    """Wire once inside the owning module. Export only the returned query."""
    def decide(key: Key) -> bool:
        return policy(load(key))
    return decide


# Build-time check. Resolve ownership and visibility from package metadata.
@dataclass(frozen=True)
class Symbol:
    owner: str
    public: bool


def allowed(source: str, target: Symbol, dependencies: Collection[str]) -> bool:
    if source == target.owner:
        return True
    return target.public and target.owner in dependencies


# TODO: Bind load and policy in the owner; pass the same query to each caller.
# query = make_query(load, policy)
# TODO: In CI, check every resolved import against the source's manifest.
# assert allowed(source, symbol, manifest[source])
