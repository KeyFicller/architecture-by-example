from collections.abc import Callable, Iterable

############ core.py
Read = Callable[[str], bytes]

def preview(read: Read, key: str, limit: int) -> bytes:
    return read(key)[:max(0, limit)]

############ adapter.py
# @to_implement Fetch yields the chunks for one key in order.
Fetch = Callable[[str], Iterable[bytes]]

def adapt(fetch: Fetch) -> Read:
    return lambda key: b"".join(fetch(key))

############ app.py
def run(fetch: Fetch, key: str, limit: int) -> bytes:
    return preview(adapt(fetch), key, limit)
