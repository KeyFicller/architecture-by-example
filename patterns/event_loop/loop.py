from collections import deque
from collections.abc import Callable

Task = Callable[[], None]
Start = Callable[[Task], None]


class Loop:
    """Deliver all callbacks on the loop thread."""

    def __init__(self) -> None:
        self._ready: deque[Task] = deque()

    def post(self, task: Task) -> None:
        self._ready.append(task)

    def wait_for(self, start: Start, resume: Task) -> None:
        pending: Task | None = resume

        def wake() -> None:
            nonlocal pending
            if pending is None:
                return
            task, pending = pending, None
            self.post(task)

        start(wake)

    def run_one(self) -> bool:
        if not self._ready:
            return False
        task = self._ready.popleft()
        task()
        return True


# TODO: Supply a nonblocking start(wake) and the remaining work.
# loop = Loop()
# loop.post(lambda: loop.wait_for(start, resume))
# loop.post(other)
# On each host turn, deliver events and call loop.run_one().
# If it returns False, wait for an event before trying again.
