from collections.abc import Callable
from .checkout.buyer import can_start
from .checkout.settings import settings
from .inventory import Lookup
from .shop import Shop, rename


def assemble(lookup: Lookup, refresh: Callable[[str], None]):
    def notify(shop: Shop) -> None:
        refresh(settings(shop))

    def change_name(shop: Shop, name: str) -> Shop:
        return rename(shop, name, notify)

    def checkout(shop: Shop, item: str) -> bool:
        return can_start(shop, item, lookup)

    return checkout, change_name
