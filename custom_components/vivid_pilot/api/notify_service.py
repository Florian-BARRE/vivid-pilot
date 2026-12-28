# ====== Code Summary ======
# NotifyService: the vivid_pilot.notify action. The user picks one or several
# groups in a list and writes a message; the usual choices (replace, urgent,
# link, picture) are plain fields, and anything else the mobile app accepts
# goes in "data". A device present in two groups receives one message. A group
# that no longer exists is logged and does not stop the others.

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import TYPE_CHECKING

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er

from ..entities import EntityKind
from ..messaging import Message, MessageOptions
from ..nodes import NodeKey

if TYPE_CHECKING:
    from ..runtime import PilotRuntime

_LOGGER = logging.getLogger(__name__)

SERVICE = "notify"
SCHEMA = vol.Schema(
    {
        vol.Required("groups"): vol.All(cv.ensure_list, [cv.entity_id], vol.Length(min=1)),
        vol.Required("message"): cv.string,
        vol.Optional("title"): cv.string,
        vol.Optional("tag"): cv.string,
        vol.Optional("thread"): cv.string,
        vol.Optional("urgent", default=False): cv.boolean,
        vol.Optional("link"): cv.string,
        vol.Optional("image"): cv.string,
        vol.Optional("data", default=dict): dict,
    }
)


class NotifyService:
    """Register the notify action and send to the chosen groups."""

    def __init__(self, hass: HomeAssistant, runtime: PilotRuntime, domain: str) -> None:
        self._hass = hass
        self._runtime = runtime
        self._domain = domain

    def register(self) -> None:
        self._hass.services.async_register(self._domain, SERVICE, self._notify, schema=SCHEMA)

    def unregister(self) -> None:
        self._hass.services.async_remove(self._domain, SERVICE)

    async def _notify(self, call: ServiceCall) -> None:
        nodes = self._nodes(call.data["groups"])
        members = self._runtime.members()
        targets = [
            leaf.entity_id
            for node in nodes
            if node.category is not None
            for leaf in members.leaves(node, (node.category,))
        ]
        options = MessageOptions(
            tag=call.data.get("tag"),
            thread=call.data.get("thread"),
            urgent=call.data["urgent"],
            link=call.data.get("link"),
            image=call.data.get("image"),
            extra=call.data["data"],
        )
        message = Message(call.data["message"], call.data.get("title"), options.to_data())
        await self._runtime.messenger.async_send(targets, message, context=call.context)

    def _nodes(self, entity_ids: Iterable[str]) -> list[NodeKey]:
        """The groups to reach; refuses the call only when none of them exists."""
        found = {entity_id: self._node(entity_id) for entity_id in entity_ids}
        nodes = [node for node in found.values() if node is not None]
        unknown = [entity_id for entity_id, node in found.items() if node is None]
        if not nodes:
            raise ServiceValidationError(
                translation_domain=self._domain,
                translation_key="not_a_group",
                translation_placeholders={"entity_id": ", ".join(unknown)},
            )
        for entity_id in unknown:
            _LOGGER.warning("Group skipped, not a notification group (entity=%s)", entity_id)
        return nodes

    def _node(self, entity_id: str) -> NodeKey | None:
        """The group behind a chosen entity (its entity id may have been renamed)."""
        entry = er.async_get(self._hass).async_get(entity_id)
        if entry is not None and entry.platform == self._domain:
            for spec in self._runtime.specs:
                if spec.kind is EntityKind.NOTIFY and spec.unique_id == entry.unique_id:
                    return spec.node
        return None
