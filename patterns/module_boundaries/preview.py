from .contract import Read


def preview(read: Read, key: str, limit: int) -> bytes:
    return read(key)[:max(0, limit)]
