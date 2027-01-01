from collections.abc import Callable, Iterable

# Supply the native driver here. Chunks arrive in order.
Fetch = Callable[[str], Iterable[bytes]]
