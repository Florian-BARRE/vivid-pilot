# ====== Code Summary ======
# Guard on the Code Summary header (AGENTS.md, Rules): every source file and
# workflow starts with `====== Code Summary ======`, so a reader knows what a
# file is for before reading it.

from __future__ import annotations

from ...support import SourceFiles

HEADER = "====== Code Summary ======"
SUFFIXES = (".py", ".ts", ".js", ".mjs", ".yml")
# Read within the first lines: a shebang or a comment opener may come first.
HEADER_WITHIN_LINES = 3

FILES = SourceFiles()


def test_every_source_file_starts_with_a_code_summary() -> None:
    """Add the header: what the file holds, in two or three lines."""
    missing = [
        FILES.relative(path)
        for path in FILES.with_suffix(*SUFFIXES)
        if HEADER
        not in "\n".join(path.read_text(encoding="utf-8").splitlines()[:HEADER_WITHIN_LINES])
    ]
    assert missing == []
