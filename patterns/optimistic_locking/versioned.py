from collections.abc import Callable
from threading import Lock
from typing import Generic, TypeVar

############ store.py
T = TypeVar("T")

class Store(Generic[T]):
    def __init__(self, initial: T):
        self._state = (initial, 0)
        self._lock = Lock()

    def read(self) -> tuple[T, int]:
        with self._lock:
            return self._state

    def commit(self, expected: int, new_value: T) -> bool:
        with self._lock:
            if self._state[1] != expected:
                return False
            self._state = (new_value, expected + 1)
            return True


############ client.py
# @to_implement Supply a pure transformation of the snapshot value.
def attempt(store: Store[T], change: Callable[[T], T]) -> bool:
    value, version = store.read()
    return store.commit(version, change(value))
