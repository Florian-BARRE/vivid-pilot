# ====== Code Summary ======
# HomePresenceSensor: is somebody (any_home) or everybody (all_home) of a label
# group at home, from the members' positions. A member whose position is
# unknown is never counted as away: when it could change the answer, the
# answer is unknown. Only who is home or away is exposed, never coordinates.

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.const import STATE_HOME

from .aggregates import UNAVAILABLE, MembersMixin
from .kinds import EntityKind


class HomePresenceSensor(MembersMixin, BinarySensorEntity):
    """On when any member (kind any_home) or every member (all_home) is home."""

    def _positions(self) -> dict[str, list[str]]:
        """Entity ids of the members, by home / away / unknown."""
        positions: dict[str, list[str]] = {"home": [], "away": [], "unknown": []}
        for entity_id in self._member_ids:
            state = self.hass.states.get(entity_id)
            if state is None or state.state in UNAVAILABLE:
                positions["unknown"].append(entity_id)
            else:
                positions["home" if state.state == STATE_HOME else "away"].append(entity_id)
        return positions

    @property
    def is_on(self) -> bool | None:
        positions = self._positions()
        # One member settles the answer: someone home, or someone away.
        any_home = self.spec.kind is EntityKind.ANY_HOME
        if positions["home" if any_home else "away"]:
            return any_home
        if positions["unknown"] or not self._member_ids:
            return None
        return not any_home

    def _attributes(self) -> dict[str, Any]:
        positions = self._positions()
        return {
            "entity_id": self._member_ids,
            "members_home": positions["home"],
            "members_away": positions["away"],
            "members_unknown": positions["unknown"],
            "count_home": len(positions["home"]),
        }
