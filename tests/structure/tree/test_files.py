# ====== Code Summary ======
# Guards on the names and sizes of the files (AGENTS.md, Rules): no source
# file over 400 lines, no catch-all name, and shared test code holds no test.
# Scope: finds a file that grew or was named by mistake; it does not try to
# catch code split or renamed only to get past it.

from __future__ import annotations

from ...support import ROOT, SourceFiles

MAX_LINES = 400
SOURCE_SUFFIXES = (".py", ".ts", ".js", ".mjs")
# Names that say nothing about a role. `helpers` is banned as a name of ours
# only: `homeassistant.helpers` is Home Assistant's.
BANNED_NAMES = frozenset({"misc", "common", "helpers", "utils", "util"})
# Over the limit today, to shrink: one line per file, with its reason.
SIZE_EXEMPTIONS: dict[str, str] = {}

FILES = SourceFiles()


def test_no_source_file_is_over_the_size_limit() -> None:
    """A file over the limit is split into a sub-package; see AGENTS.md."""
    too_long = {
        FILES.relative(path): lines
        for path in FILES.with_suffix(*SOURCE_SUFFIXES)
        if (lines := len(path.read_text(encoding="utf-8").splitlines())) > MAX_LINES
    }
    assert {name for name in too_long if name not in SIZE_EXEMPTIONS} == set(), too_long
    # An exemption that is no longer needed is removed, so the list stays true.
    assert [name for name in SIZE_EXEMPTIONS if name not in too_long] == []


def test_no_file_or_folder_has_a_catch_all_name() -> None:
    """Name a file after what it provides (tests/support/clock.py, not helpers.py)."""
    banned = [
        FILES.relative(path)
        for path in FILES.with_suffix(*SOURCE_SUFFIXES)
        if BANNED_NAMES & {path.stem, *path.relative_to(ROOT).parts[:-1]}
    ]
    assert banned == []


def test_shared_test_code_holds_no_test() -> None:
    """tests/support/ provides fakes, builders and clocks; tests live beside it."""
    assert [path.name for path in (ROOT / "tests" / "support").glob("test_*.py")] == []
