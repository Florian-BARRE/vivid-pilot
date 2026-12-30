# ====== Code Summary ======
# HousePackageView: serves a house package (the zip the Vivid Cards 3D card
# shows) to signed-in users only. Home Assistant's own `www` folder is public
# and its media folder refuses anything but audio, video and images, so the
# packages live in a folder of their own under the configuration folder.
# The view only reads: one flat folder, names of a fixed shape, a size bound.

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

# A package name: no folder, no dot but the extension's, nothing to escape.
_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}\.zip")
# The browser may keep its copy but asks before each use; proxies keep nothing.
_CACHE_CONTROL = "private, no-cache"

# ====== Settings ======


@dataclass(frozen=True, slots=True)
class HousePackageSettings:
    """Where the packages are served, where they live and how big one may be."""

    url: str
    view_name: str
    folder: Path
    max_bytes: int


# ====== View ======


class HousePackageView(HomeAssistantView):
    """`GET <url>/<name>.zip`: one house package, for any signed-in user."""

    # Home Assistant's default, written down because it is the point of the view.
    requires_auth = True

    _registered_key = "vivid_pilot_house_view_registered"

    def __init__(self, hass: HomeAssistant, settings: HousePackageSettings) -> None:
        self._hass = hass
        self._settings = settings
        self.url = f"{settings.url}/{{name}}"
        self.name = settings.view_name

    def add_route(self) -> None:
        """Add the route, once per Home Assistant run: aiohttp cannot remove one."""
        if self._hass.data.get(self._registered_key):
            return
        self._hass.http.register_view(self)
        self._hass.data[self._registered_key] = True
        _LOGGER.debug("END house view add_route (url=%s)", self.url)

    async def get(self, request: web.Request, name: str) -> web.StreamResponse:
        """Serve the package, or answer without saying more than a status."""
        _LOGGER.debug("START house package read (name=%r)", name[:80])
        # 1. The name alone decides the file: nothing of it reaches the disk before.
        if not _NAME.fullmatch(name):
            raise web.HTTPNotFound
        # 2. The file must be a regular file of the folder, within the bound.
        path = self._settings.folder / name
        size = await self._hass.async_add_executor_job(self._size, path)
        if size is None:
            raise web.HTTPNotFound
        if size > self._settings.max_bytes:
            _LOGGER.warning("House package refused, too large (name=%s, bytes=%d)", name, size)
            raise web.HTTPRequestEntityTooLarge(max_size=self._settings.max_bytes, actual_size=size)
        _LOGGER.debug("END house package read (name=%s, bytes=%d)", name, size)
        return web.FileResponse(
            path,
            headers={
                "Cache-Control": _CACHE_CONTROL,
                "Content-Type": "application/zip",
                "X-Content-Type-Options": "nosniff",
            },
        )

    def _size(self, path: Path) -> int | None:
        """The size of a regular file that really sits in the folder, else None."""
        try:
            # A link is followed: what it points to must still be in the folder.
            real = path.resolve(strict=True)
            if real.parent != self._settings.folder.resolve() or not real.is_file():
                return None
            return real.stat().st_size
        except OSError:
            return None
