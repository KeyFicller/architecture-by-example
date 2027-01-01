from .adapter import adapt
from .contract import Read
from .source import Fetch


def assemble(fetch: Fetch) -> Read:
    # Bind at startup. Pass the resulting function to each consumer.
    return adapt(fetch)
