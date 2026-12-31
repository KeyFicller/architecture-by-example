from collections.abc import Callable
from .shop import Shop

# Supply a stock lookup keyed by shop ID and item ID.
Lookup = Callable[[str, str], int]


def available(shop: Shop, item: str, lookup: Lookup) -> bool:
    return lookup(shop.id, item) > 0
