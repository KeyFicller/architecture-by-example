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

    def wait_for(self, start: Start, resume: Task) -> Task:
        pending: Task | None = resume
        queued = False

        def cancel():
            nonlocal pending
            pending = None

        def run():
            callback = pending
            cancel()
            if callback is not None:
                callback()

        def wake():
            nonlocal queued
            if not queued and pending is not None:
                queued = True
                self.post(run)

        start(wake)
        return cancel

    def run_one(self) -> bool:
        if not self._ready:
            return False
        task = self._ready.popleft()
        task()
        return True


############ parent.py
def cancel_group(children: list[Task]):
    for cancel in children:
        cancel()
