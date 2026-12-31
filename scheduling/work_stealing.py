from collections import deque
from queue import Empty
from threading import Lock
from typing import Generic, TypeVar

Task = TypeVar("Task")


class ReadyQueues(Generic[Task]):
    def __init__(self, workers: int):
        if workers < 1:
            raise ValueError("No workers")
        self._queues: list[deque[Task]] = [deque() for _ in range(workers)]
        self._locks = [Lock() for _ in range(workers)]

    def _check(self, index: int) -> None:
        if not 0 <= index < len(self._queues):
            raise IndexError(index)

    def push(self, owner: int, task: Task) -> None:
        self._check(owner)
        with self._locks[owner]:
            self._queues[owner].append(task)

    def take(self, worker: int) -> Task:
        self._check(worker)
        with self._locks[worker]:
            local = self._queues[worker]
            if local:
                return local.pop()

        for offset in range(1, len(self._queues)):
            peer = (worker + offset) % len(self._queues)
            with self._locks[peer]:
                ready = self._queues[peer]
                if ready:
                    return ready.popleft()
        raise Empty


# TODO: Supply a task type, the worker IDs and an idle policy.
# queues = ReadyQueues[Job](worker_count)
# queues.push(owner, ready_task())
# try:
#     task = queues.take(worker)
# except Empty:
#     wait_or_retry(worker)
# else:
#     run(task)
