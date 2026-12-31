from collections import deque
from queue import Empty
from typing import Generic, TypeVar

Task = TypeVar("Task")


class ReadyQueues(Generic[Task]):
    def __init__(self, workers: int):
        if workers < 1:
            raise ValueError("No workers")
        self._queues: list[deque[Task]] = [deque() for _ in range(workers)]

    def _check(self, index: int) -> None:
        if not 0 <= index < len(self._queues):
            raise IndexError(index)

    def push(self, owner: int, task: Task) -> None:
        self._check(owner)
        self._queues[owner].append(task)

    def take(self, worker: int) -> Task:
        self._check(worker)
        # Each deque pop claims a task in one thread-safe operation.
        try:
            return self._queues[worker].pop()
        except IndexError:
            pass

        for offset in range(1, len(self._queues)):
            peer = (worker + offset) % len(self._queues)
            try:
                return self._queues[peer].popleft()
            except IndexError:
                continue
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
