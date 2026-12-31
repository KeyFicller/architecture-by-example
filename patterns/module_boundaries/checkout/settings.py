from ..forms import heading
from ..shop import Shop


def settings(shop: Shop) -> str:
    return heading(shop) + " / Checkout"
