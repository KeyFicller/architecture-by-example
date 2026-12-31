from collections.abc import Hashable


class PagePool:
    """Serialize access. The caller owns the fixed-size backing frames."""

    def __init__(self, capacity: int) -> None:
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Expected a positive frame count")
        self._free = list(reversed(range(capacity)))
        self._tables: dict[Hashable, list[int]] = {}

    def allocate(self, key: Hashable, count: int) -> bool:
        if type(count) is not int or count < 1:
            raise ValueError("Expected a positive page count")
        if key in self._tables or count > len(self._free):
            return False

        table = [0] * count
        self._tables[key] = table
        for page in range(count):
            table[page] = self._free.pop()
        return True

    def frame(self, key: Hashable, page: int) -> int:
        if type(page) is not int or page < 0:
            raise IndexError(page)
        return self._tables[key][page]

    def release(self, key: Hashable) -> bool:
        table = self._tables.pop(key, None)
        if table is None:
            return False
        self._free.extend(table)
        return True


# TODO: Supply fixed-size storage and a unique key per live object.
# pool = PagePool(len(storage))
# if pool.allocate(key, pages_needed):
#     try:
#         use(storage[pool.frame(key, page)])
#     finally:
#         pool.release(key)
