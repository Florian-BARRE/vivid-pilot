# ====== Code Summary ======
# NotifyGroupEntity: every device of a label group as one notify entity.
# notify.send_message on it reaches each member; the richer vivid_pilot.notify
# action targets the same entity.

from __future__ import annotations

from typing import Any

from homeassistant.components.notify import NotifyEntity, NotifyEntityFeature

from ..messaging import Message
from .aggregates import MembersMixin


class NotifyGroupEntity(MembersMixin, NotifyEntity):
    """Send one message to every member of the group."""

    _attr_supported_features = NotifyEntityFeature.TITLE

    def _attributes(self) -> dict[str, Any]:
        return {"entity_id": self._member_ids}

    async def async_send_message(self, message: str, title: str | None = None) -> None:
        await self._ctx.messenger.async_send(
            self._member_ids, Message(message, title), context=self._context
        )
