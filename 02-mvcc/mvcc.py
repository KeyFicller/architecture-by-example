"""A single-threaded, deterministic schedule over committed row versions."""
from dataclasses import dataclass, field
import json


@dataclass
class Transaction:
    snapshot: int
    reads: set = field(default_factory=set)
    writes: dict = field(default_factory=dict)


class Store:
    def __init__(self):
        self.clock = 0
        self.rows = {"A": [(0, True)], "B": [(0, True)]}

    def begin(self):
        return Transaction(self.clock)

    def read(self, tx, key):
        tx.reads.add(key)
        if key in tx.writes:
            return tx.writes[key]
        for version, value in reversed(self.rows[key]):
            if version <= tx.snapshot:
                return value
        raise KeyError(key)

    def commit(self, tx, validate_reads=False):
        # Validation and publication are one atomic step in this scheduler.
        watched = set(tx.writes)
        if validate_reads:
            watched.update(tx.reads)
        conflicts = sorted(k for k in watched if self.rows[k][-1][0] > tx.snapshot)
        if conflicts:
            return conflicts
        if tx.writes:
            self.clock += 1
            for key, value in tx.writes.items():
                self.rows[key].append((self.clock, value))
        return []


def run(schedule, validate_reads):
    db, txs, views, pending, steps = Store(), {}, {}, {}, []
    for who, action in schedule:
        conflicts = []
        if action == "begin":
            txs[who] = db.begin()
        elif action == "read":
            tx = txs[who]
            views[who] = {key: db.read(tx, key) for key in db.rows}
            if sum(views[who].values()) >= 2:
                tx.writes[who] = False
                pending[who] = True
            else:
                pending[who] = False
        elif action == "commit":
            conflicts = db.commit(txs[who], validate_reads)
            pending.pop(who)
            action = "abort" if conflicts else ("commit" if txs[who].writes else "stay")
        else:
            raise ValueError(action)
        steps.append(dict(who=who, action=action, snapshot=txs[who].snapshot,
                          clock=db.clock, conflicts=conflicts, pending=pending.copy(),
                          views=views.copy(), snapshots={k: t.snapshot for k,t in txs.items()},
                          rows={k: list(chain) for k,chain in db.rows.items()},
                          on=sum(chain[-1][1] for chain in db.rows.values())))
    return steps


def experiments():
    def schedule(order):
        actions = {k: iter(["begin", "read", "commit"]) for k in "AB"}
        return [(k, next(actions[k])) for k in order]

    return {
        "serial": run(schedule("AAABBB"), False),
        # B delays reading until after A commits, but its snapshot was taken earlier.
        "snapshot": run(schedule("ABAABB"), False),
        "validate": run(schedule("ABAABB"), True),
    }


if __name__ == "__main__":
    print(json.dumps(experiments(), indent=2))
