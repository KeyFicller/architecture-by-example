from ..inventory import Lookup, available
from ..shop import Shop


def can_start(shop: Shop, item: str, lookup: Lookup) -> bool:
    # Preflight only. Reserve inventory when placing the order.
    return available(shop, item, lookup)
