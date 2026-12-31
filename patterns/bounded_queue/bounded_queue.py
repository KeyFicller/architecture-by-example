from queue import Full, Queue
from typing import Generic, TypeVar

T = TypeVar("T")


class BoundedQueue(Generic[T]):
    def __init__(self, capacity: int) -> None:
        # Queue treats a nonpositive maxsize as unbounded.
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Expected positive integer capacity")
        self._items: Queue[T] = Queue(maxsize=capacity)

    def offer(self, item: T) -> bool:
        try:
            self._items.put_nowait(item)
        except Full:
            return False
        return True

    def take(self) -> T:
        return self._items.get_nowait()  # Raises queue.Empty.


# TODO: Choose a task type, capacity and overload policy.
# queue = BoundedQueue[Task](capacity)
# Producer: if not queue.offer(task): reject(task)
# Worker: handle Empty or process the result of queue.take().
