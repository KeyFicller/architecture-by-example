from collections.abc import Callable
from .contract import Read


def write(read: Read, key: str, sink: Callable[[bytes], None]) -> None:
    sink(read(key))
