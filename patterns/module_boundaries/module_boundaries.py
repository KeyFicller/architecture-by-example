from collections.abc import Callable, Iterable, Mapping, Set
from dataclasses import dataclass


############ contract.py
# A successful read returns the complete value, including an empty one.
Read = Callable[[str], bytes]


############ preview.py
def preview(read: Read, key: str, limit: int) -> bytes:
    return read(key)[:max(0, limit)]


############ validate.py
def validate(read: Read, key: str, accept: Callable[[bytes], bool]) -> bool:
    return accept(read(key))


############ write.py
def write(read: Read, key: str, sink: Callable[[bytes], None]) -> None:
    sink(read(key))


############ source.py
# Supply the native driver here. Chunks arrive in order.
Fetch = Callable[[str], Iterable[bytes]]


############ adapter.py
def adapt(fetch: Fetch) -> Read:
    def read(key: str) -> bytes:
        return b"".join(fetch(key))

    return read


############ app.py
def assemble(fetch: Fetch) -> Read:
    # Bind at startup. Pass the resulting function to each consumer.
    return adapt(fetch)


############ packages.py
def packages() -> dict[str, set[str]]:
    return {
        "preview": {"contract"},
        "validate": {"contract"},
        "write": {"contract"},
        "contract": set(),
        "adapter": {"contract", "source"},
        "source": set(),
    }


############ impact.py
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


############ boundary.py
@dataclass(frozen=True)
class Reference:
    source: str
    target: str
    exported: bool  # Visibility of the symbol in the target package.


def verify(root: str, deps: Mapping[str, Set[str]], refs: Iterable[Reference],
           boot_and_test: Callable[[str, Set[str]], bool]) -> str:
    loaded: set[str] = set()
    pending = [root]
    while pending:
        package = pending.pop()
        if package not in loaded:
            loaded.add(package)
            pending.extend(deps[package])

    for ref in refs:
        if ref.source not in loaded or ref.source == ref.target:
            continue
        if ref.target not in deps[ref.source]:
            return "undeclared"
        if not ref.exported:
            return "private"

    return "pass" if boot_and_test(root, loaded) else "isolation"


# Supply resolved references from your build tools. Run the callback in
# a fresh process with only the listed packages and external libraries.
