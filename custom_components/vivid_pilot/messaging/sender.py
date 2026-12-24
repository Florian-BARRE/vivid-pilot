# ====== Code Summary ======
# GroupMessenger: sends one message to many notify entities at once. A plain
# message goes through notify.send_message. A message with data (tag, buttons,
# priority...) goes through the mobile app's own action of each phone, the
# only one that carries data; a device without such an action gets the plain
# message. Each device is bounded in time and fails alone: the others still
# receive the message.

from __future__ import annotations

import asyncio
import logging
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .mobile_app import MobileAppActions

_LOGGER = logging.getLogger(__name__)

NOTIFY_DOMAIN = "notify"


@dataclass(frozen=True, slots=True)
class Message:
    """What to send; data is what only the mobile app understands."""

    text: str
    title: str | None = None
    data: dict[str, Any] = field(default_factory=dict)


class GroupMessenger:
    """Deliver one message to every member of one or several groups."""

    def __init__(
        self,
        hass: HomeAssistant,
        mobile_app: MobileAppActions,
        domain: str,
        timeout_seconds: float,
    ) -> None:
        self._hass = hass
        self._mobile_app = mobile_app
        self._domain = domain
        self._timeout_seconds = timeout_seconds

    async def async_send(
        self, entity_ids: Iterable[str], message: Message, context: Context | None = None
    ) -> None:
        """Send to each entity once; raise only when nobody could be reached."""
        targets = list(dict.fromkeys(entity_ids))
        _LOGGER.debug("START group message (members=%d)", len(targets))
        results = await asyncio.gather(
            *(self._deliver(entity_id, message, context) for entity_id in targets)
        )
        delivered = sum(results)
        _LOGGER.debug("END group message (delivered=%d, members=%d)", delivered, len(targets))
        if not delivered:
            raise HomeAssistantError(
                translation_domain=self._domain, translation_key="nobody_notified"
            )

    # ====== Helpers ======

    async def _deliver(self, entity_id: str, message: Message, context: Context | None) -> bool:
        """Send to one device; False (and a log) when it could not be reached."""
        state = self._hass.states.get(entity_id)
        if state is None or state.state == STATE_UNAVAILABLE:
            _LOGGER.warning("Message not sent, device unavailable (entity=%s)", entity_id)
            return False
        try:
            async with asyncio.timeout(self._timeout_seconds):
                await self._call(entity_id, message, context)
        except Exception as error:  # boundary: one device must not stop the others
            _LOGGER.warning(
                "Message not sent (entity=%s, error=%s)", entity_id, type(error).__name__
            )
            _LOGGER.debug("Message failure detail (entity=%s)", entity_id, exc_info=True)
            return False
        return True

    async def _call(self, entity_id: str, message: Message, context: Context | None) -> None:
        payload: dict[str, Any] = {"message": message.text}
        if message.title:
            payload["title"] = message.title
        action = self._mobile_app.action_of(entity_id) if message.data else None
        if action:
            payload["data"] = message.data
        else:
            action = "send_message"
            payload[ATTR_ENTITY_ID] = entity_id
        await self._hass.services.async_call(
            NOTIFY_DOMAIN, action, payload, blocking=True, context=context
        )
