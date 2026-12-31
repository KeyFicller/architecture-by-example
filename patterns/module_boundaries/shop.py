from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Shop:
    id: str
    name: str


def rename(shop: Shop, name: str, notify: Callable[[Shop], None]) -> Shop:
    updated = Shop(shop.id, name)
    notify(updated)
    return updated
