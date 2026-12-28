# ====== Code Summary ======
# Shared test code, named for what it provides: `tick` moves the clock,
# `SourceFiles` lists the hand-written files the structure guards read.

from .clock import tick
from .sources import INTEGRATION, ROOT, SourceFiles

__all__ = ["INTEGRATION", "ROOT", "SourceFiles", "tick"]
