from collections.abc import Callable
from .contract import Read


def validate(read: Read, key: str, accept: Callable[[bytes], bool]) -> bool:
    return accept(read(key))
