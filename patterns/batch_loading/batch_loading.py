from collections.abc import Callable, Mapping, Sequence

############ contract.py
# @to_implement FetchMany reads one batch. Omit missing keys.
FetchMany = Callable[[Sequence], Mapping]

############ loader.py
def load(keys: Sequence, limit: int, fetch_many: FetchMany):
    if limit < 1:
        raise ValueError("limit must be positive")
    unique = list(dict.fromkeys(keys))
    found = {}
    for start in range(0, len(unique), limit):
        batch = unique[start:start + limit]
        found.update(fetch_many(batch))
    return [found.get(key) for key in keys]
