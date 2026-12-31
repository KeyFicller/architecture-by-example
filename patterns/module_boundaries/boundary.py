"""Run after validating the package manifests form a DAG."""
from collections.abc import Callable, Iterable, Mapping, Set
from dataclasses import dataclass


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
