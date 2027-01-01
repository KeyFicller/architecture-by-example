from collections.abc import Callable

# A successful read returns the complete value, including an empty one.
Read = Callable[[str], bytes]
