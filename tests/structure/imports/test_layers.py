# ====== Code Summary ======
# Guards on the import graph of the integration (docs/architecture.md,
# "Layers"): a sub-package imports only the sub-packages its layer allows,
# always through their facade, only runtime.py assembles, and each facade
# declares what it exports. The sources are parsed, never run.
# Scope: finds an import added in the wrong direction by mistake; it does not
# follow imports hidden in strings or importlib calls.

from __future__ import annotations

import ast
from pathlib import Path

from ...support import INTEGRATION

# Sub-package -> the sub-packages it may import. Adding an edge here is a
# design decision: write it in docs/architecture.md too.
ALLOWED: dict[str, frozenset[str]] = {
    "tree": frozenset(),
    "storage": frozenset(),
    "panel": frozenset(),
    "house": frozenset(),
    "messaging": frozenset(),
    "nodes": frozenset({"tree"}),
    "power": frozenset({"nodes", "tree"}),
    "memory": frozenset({"nodes", "storage"}),
    "control": frozenset({"memory", "nodes", "tree"}),
    "entities": frozenset({"control", "memory", "messaging", "nodes", "power", "tree"}),
    "api": frozenset({"entities", "messaging", "nodes", "tree"}),
}
# Root modules any sub-package may import: constants and the language table.
SHARED_MODULES = frozenset({"const", "language"})
# The composition root: imported for typing only, by the API that serves it.
RUNTIME = "runtime"
RUNTIME_TYPING_ONLY = frozenset({"api"})


def _packages() -> list[Path]:
    return sorted(path for path in INTEGRATION.iterdir() if (path / "__init__.py").is_file())


def _typing_only(tree: ast.Module) -> set[ast.ImportFrom]:
    """The imports written under `if TYPE_CHECKING:`."""
    guarded: set[ast.ImportFrom] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and ast.unparse(node.test).endswith("TYPE_CHECKING"):
            guarded |= {item for item in ast.walk(node) if isinstance(item, ast.ImportFrom)}
    return guarded


def _violations(package: Path) -> list[str]:
    """Every import of a module of `package` the table does not allow."""
    found: list[str] = []
    for path in sorted(package.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        typing_only = _typing_only(tree)
        for node in ast.walk(tree):
            # Only imports that leave the sub-package: `from ..x import y`.
            if not isinstance(node, ast.ImportFrom) or node.level != 2 or not node.module:
                continue
            target, _, inner = node.module.partition(".")
            where = f"{package.name}/{path.name}:{node.lineno} imports {node.module}"
            if target in SHARED_MODULES:
                continue
            if target == RUNTIME:
                if package.name not in RUNTIME_TYPING_ONLY or node not in typing_only:
                    found.append(f"{where}: only for typing, and only from the API")
            elif target not in ALLOWED[package.name]:
                found.append(f"{where}: not allowed for this layer")
            elif inner:
                found.append(f"{where}: import from the facade (..{target})")
    return found


def test_every_sub_package_is_in_the_layer_table() -> None:
    """A new sub-package declares what it may import, here and in the architecture."""
    assert {package.name for package in _packages()} == set(ALLOWED)


def test_imports_follow_the_layers_and_go_through_facades() -> None:
    """Move the code, or inject what is needed through the constructor."""
    assert [line for package in _packages() for line in _violations(package)] == []


def test_every_facade_declares_what_it_exports() -> None:
    """Each sub-package's __init__.py lists its public names in __all__."""
    missing = [
        package.name
        for package in _packages()
        if "__all__" not in (package / "__init__.py").read_text(encoding="utf-8")
    ]
    assert missing == []


def test_only_the_composition_root_imports_the_runtime_at_run_time() -> None:
    """Root modules other than __init__.py never import runtime.py."""
    offenders = [
        path.name
        for path in sorted(INTEGRATION.glob("*.py"))
        if path.name not in ("__init__.py", "runtime.py")
        and any(
            isinstance(node, ast.ImportFrom) and node.module == RUNTIME
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
        )
    ]
    assert offenders == []
