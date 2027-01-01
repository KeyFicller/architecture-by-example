from collections.abc import Iterable, Mapping


def impact(deps: Mapping[str, Iterable[str]], changed: str) -> set[str]:
    callers: dict[str, set[str]] = {name: set() for name in deps}
    for caller, targets in deps.items():
        for target in targets:
            callers[target].add(caller)

    affected = {changed}
    pending = [changed]
    while pending:
        current = pending.pop()
        for caller in callers[current]:
            if caller not in affected:
                affected.add(caller)
                pending.append(caller)
    return affected
