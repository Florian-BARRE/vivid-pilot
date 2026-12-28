# ====== Code Summary ======
# EntityKind: the closed set of what a generated entity is for its node. Its
# values are public: every generated entity carries one in its
# `vivid_pilot_kind` attribute, which Vivid Cards reads (the card contract,
# docs/reference/entities.md), and they are part of the unique ids. Renaming
# or removing a value breaks the cards and the entity registry: add, never
# rename.

from __future__ import annotations

from enum import StrEnum


class EntityKind(StrEnum):
    """What a generated entity is for its node."""

    GROUP = "group"  # light / switch group of a category
    STATE = "state"  # memory scene of a node
    ANY = "any"  # openings and presence: on when any member is on
    MEAN = "mean"  # climate measures
    MIN = "min"
    MAX = "max"
    POWER = "power"
    ENERGY = "energy"
    BATTERY = "battery"  # lowest battery level
    STRIP_POWER = "strip_power"  # computed power of one WLED strip
    NOTIFY = "notify"  # label groups only: one message to every member
    ANY_HOME = "any_home"  # label groups only: someone is home
    ALL_HOME = "all_home"  # label groups only: everyone is home
