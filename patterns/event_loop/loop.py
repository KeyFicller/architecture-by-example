from collections import deque
from collections.abc import Callable

############ io.py
Task = Callable[[], None]
# @to_implement Start I/O without blocking. Deliver wake on the loop thread.
Start = Callable[[Task], None]

############ loop.py
class Loop:
    def __init__(self):
        self._ready = deque()

    def post(self, task: Task):
        self._ready.append(task)

    def wait_for(self, start: Start, resume: Task):
        pending: Task | None = resume

        def wake():
            nonlocal pending
            if pending is not None:
                task, pending = pending, None
                self.post(task)

        start(wake)

    def run_one(self) -> bool:
        if not self._ready:
            return False
        task = self._ready.popleft()
        task()
        return True
