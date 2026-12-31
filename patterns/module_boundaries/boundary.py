"""One ordered workflow. Only its coordinator knows which owner runs next."""
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import Enum


class Reply(Enum):
    CONFIRMED = 1
    UNKNOWN = 2
    REJECTED = 3


@dataclass(frozen=True)
class Progress:
    run: str
    cursor: int = 0
    blocked: bool = False


# Every command is a public operation on one state owner.
# The owner must deduplicate (run, cursor) atomically with its own change.
Command = Callable[[str, int], Reply]


def advance(p: Progress, plan: Sequence[Command],
            save: Callable[[Progress], None]) -> Progress:
    if not 0 <= p.cursor <= len(plan):
        raise ValueError("invalid cursor")
    if p.blocked or p.cursor == len(plan):
        return p

    command = plan[p.cursor]
    reply = command(p.run, p.cursor)
    if reply is Reply.UNKNOWN:
        return p  # Reconcile or retry with the same operation key.

    if reply is Reply.CONFIRMED:
        next_state = Progress(p.run, p.cursor + 1)
    else:
        next_state = Progress(p.run, p.cursor, blocked=True)
    save(next_state)
    return next_state


# TODO: Persist an initial Progress and pin the plan and inputs per run.
# Under one writer per run, reload before each call, including after errors.
# advance(store.load(run), plan_for(run), store.save)
