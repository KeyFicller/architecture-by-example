from collections.abc import Callable
from time import monotonic_ns
from typing import NamedTuple

############ context.py
class Context(NamedTuple):
    trace: str
    id: str


class Span(NamedTuple):
    current: Context
    parent: str
    name: str
    elapsed_ns: int
    failed: bool


############ scope.py
# @to_implement Export completed spans without raising.
Emit = Callable[[Span], None]

def observe(caller: Context, span_id: str, name: str, emit: Emit,
            work: Callable[[Context], None]):
    current = Context(caller.trace, span_id)
    start = monotonic_ns()
    failed = True
    try:
        work(current)
        failed = False
    finally:
        emit(Span(current, caller.id, name, monotonic_ns() - start, failed))


############ collector.py
def rebuild(spans: list[Span]) -> dict[Context, list[Span]]:
    children = {}
    for span in spans:
        parent = Context(span.current.trace, span.parent)
        children.setdefault(parent, []).append(span)
    return children
