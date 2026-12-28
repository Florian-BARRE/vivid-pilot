# ====== Code Summary ======
# Guards on the names, sizes and places of the files (CONTRIBUTING.md): no
# source file over 400 lines, no catch-all name, shared test code holds no
# test, and a test sits at the path of what it tests.
# Scope: finds a file that grew or was named by mistake; it does not try to
# catch code split or renamed only to get past it.

from __future__ import annotations

from ...support import INTEGRATION, ROOT, SourceFiles

MAX_LINES = 400
SOURCE_SUFFIXES = (".py", ".ts", ".js", ".mjs")
# Names that say nothing about a role. `helpers` is banned as a name of ours
# only: `homeassistant.helpers` is Home Assistant's.
BANNED_NAMES = frozenset({"misc", "common", "helpers", "utils", "util"})
# Over the limit today, to shrink: one line per file, with its reason.
SIZE_EXEMPTIONS: dict[str, str] = {}

# Folders of tests/ that mirror nothing: shared code and these guards.
TEST_FOLDERS_OF_THEIR_OWN = frozenset({"support", "structure"})
# Tests at the root of tests/: each names the root module it tests.
ROOT_TESTS: dict[str, str] = {
    "test_language.py": "language.py",
    "test_runtime.py": "runtime.py",
    "test_setup.py": "__init__.py",  # config flow, setup and unload of the entry
}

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


def test_the_tests_mirror_the_integration() -> None:
    """tests/<package>/ tests custom_components/vivid_pilot/<package>/; see CONTRIBUTING.md."""
    tests = ROOT / "tests"
    folders = {
        path.name
        for path in tests.iterdir()
        if path.is_dir() and not path.name.startswith((".", "__"))
    }
    packages = {path.name for path in INTEGRATION.iterdir() if (path / "__init__.py").is_file()}
    assert folders - TEST_FOLDERS_OF_THEIR_OWN - packages == set()
    # A test at the root tests a root module, named here; any other goes in its folder.
    assert {path.name for path in tests.glob("test_*.py")} == set(ROOT_TESTS)
    assert [module for module in ROOT_TESTS.values() if not (INTEGRATION / module).is_file()] == []
