from collections.abc import Mapping
from .checkout.total import total
from .pricing.api import Quote, Rule, make_quote


def assemble(delivery: Quote, rules: Mapping[str, Rule]) -> Quote:
    # Bind adapters at startup, outside the shared foundation.
    tax = make_quote(rules)
    return lambda request: total(request, delivery, tax)


# Supply your delivery adapter and region-specific rules here.
# checkout = assemble(delivery, rules)
