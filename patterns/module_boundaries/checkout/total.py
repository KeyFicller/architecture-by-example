from ..core.value import Request
from ..pricing.api import Quote


def total(request: Request, delivery: Quote, tax: Quote) -> int:
    # Only values cross the boundary. Neither quote calls Checkout.
    shipping = delivery(request)
    taxes = tax(request)
    return request.amount + shipping + taxes
