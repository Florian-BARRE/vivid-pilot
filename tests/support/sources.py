# ====== Code Summary ======
# SourceFiles: the files of the repository the structure guards read, without
# what is installed or generated (virtual environment, node_modules, caches,
# the built panel bundle).

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = ROOT / "custom_components" / "vivid_pilot"

_SKIPPED_PARTS = frozenset({".git", ".venv", "node_modules", "__pycache__", ".pytest_cache"})
_GENERATED = INTEGRATION / "frontend"


class SourceFiles:
    """List the hand-written files of the repository by suffix."""

    def __init__(self, root: Path = ROOT) -> None:
        self._root = root

    def with_suffix(self, *suffixes: str) -> list[Path]:
        """Every hand-written file ending with one of the suffixes, sorted."""
        return sorted(
            path
            for path in self._root.rglob("*")
            if path.is_file()
            and path.suffix in suffixes
            and not _SKIPPED_PARTS & set(path.relative_to(self._root).parts)
            and _GENERATED not in path.parents
        )

    def relative(self, path: Path) -> str:
        """The path as written in a failure message."""
        return path.relative_to(self._root).as_posix()
