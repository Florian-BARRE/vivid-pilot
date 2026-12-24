# ====== Code Summary ======
# MobileAppActions: finds the notify action the Home Assistant mobile app
# registers for a phone (notify.mobile_app_<phone>), the only one that carries
# data such as a tag or buttons. The one place that knows the mobile app.

from __future__ import annotations

from homeassistant.const import CONF_WEBHOOK_ID
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

MOBILE_APP_DOMAIN = "mobile_app"


class MobileAppActions:
    """Look up the mobile app's own action of a phone."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._hass = hass

    def action_of(self, entity_id: str) -> str | None:
        """Action name of a phone's notify entity, None for any other device."""
        entry = er.async_get(self._hass).async_get(entity_id)
        if entry is None or entry.platform != MOBILE_APP_DOMAIN or not entry.config_entry_id:
            return None
        config = self._hass.config_entries.async_get_entry(entry.config_entry_id)
        if config is None or MOBILE_APP_DOMAIN not in self._hass.config.components:
            return None
        # Imported here: the mobile app is an optional integration.
        from homeassistant.components.mobile_app.util import get_notify_service

        return get_notify_service(self._hass, config.data[CONF_WEBHOOK_ID])
