from .contract import Read
from .source import Fetch


def adapt(fetch: Fetch) -> Read:
    def read(key: str) -> bytes:
        return b"".join(fetch(key))

    return read
