from collections import deque
from queue import Empty
from threading import Lock
from typing import Generic, TypeVar

T = TypeVar("T")


class BoundedQueue(Generic[T]):
    def __init__(self, capacity: int) -> None:
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Expected positive integer capacity")
        self._limit = capacity
        self._items: deque[T] = deque()
        self._lock = Lock()

    def offer(self, item: T) -> bool:
        with self._lock:
            if len(self._items) >= self._limit:
                return False
            self._items.append(item)
            return True

    def take(self) -> T:
        with self._lock:
            if not self._items:
                raise Empty
            return self._items.popleft()


# TODO: Choose a task type, capacity and overload policy.
# queue = BoundedQueue[Task](capacity)
# Producer: if not queue.offer(task): reject(task)
# Worker: handle Empty or process the result of queue.take().
