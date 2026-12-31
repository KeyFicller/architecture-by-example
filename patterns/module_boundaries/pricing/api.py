from collections.abc import Callable, Mapping
from ..core.value import Request

Rule = Callable[[int], int]
Quote = Callable[[Request], int]


def make_quote(rules: Mapping[str, Rule]) -> Quote:
    # Keep the lookup private. Replace it here to change storage.
    by_region = dict(rules)

    def quote(request: Request) -> int:
        rule = by_region[request.region]
        return rule(request.amount)

    return quote
