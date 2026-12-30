# ====== Code Summary ======
# Constants shared by every module of the Vivid Pilot integration: domain,
# storage identifiers, panel and websocket names. No logic lives here.

from __future__ import annotations

from typing import Final

# ====== Integration ======
DOMAIN: Final = "vivid_pilot"
INTEGRATION_TITLE: Final = "Vivid Pilot"

# ====== Storage ======
# Bump STORAGE_VERSION only together with a migration in PilotStore.
STORAGE_KEY: Final = DOMAIN
STORAGE_VERSION: Final = 1

# ====== Panel ======
PANEL_URL_PATH: Final = "vivid-pilot"
PANEL_ELEMENT_NAME: Final = "vivid-pilot-panel"
PANEL_TITLE: Final = "Vivid Pilot"
PANEL_ICON: Final = "mdi:steering"
PANEL_STATIC_URL: Final = "/vivid_pilot_static"
PANEL_BUNDLE_FILE: Final = "vivid-pilot-panel.js"
PANEL_FRONTEND_DIR: Final = "frontend"

# ====== House packages ======
# The zip a Vivid Cards 3D card shows, served to signed-in users only. The URL
# is part of the card contract: Vivid Cards accepts it as a package address.
HOUSE_PACKAGE_URL: Final = "/api/vivid_pilot/house"
HOUSE_PACKAGE_VIEW_NAME: Final = "api:vivid_pilot:house"
# Folder of the packages, under Home Assistant's configuration folder.
HOUSE_PACKAGE_FOLDER: Final = "vivid_pilot/houses"
# The largest package Vivid Cards opens.
HOUSE_PACKAGE_MAX_BYTES: Final = 100 * 1024 * 1024

# ====== Websocket API ======
# Commands are "vivid_pilot/<name>"; see api/websocket.py for the list.
WS_PREFIX: Final = DOMAIN

# ====== Generated entities ======
SIGNAL_REFRESH: Final = f"{DOMAIN}_refresh"
# The node devices' name and model, in Home Assistant's language (English for
# any other): device names are not translated by Home Assistant itself.
HOME_DEVICE_NAMES: Final = {"en": "Home", "fr": "Maison"}
NODE_MODELS: Final = {
    "en": {"home": "Home", "room": "Room", "label": "Label"},
    "fr": {"home": "Maison", "room": "Pièce", "label": "Étiquette"},
}


# ====== Power ======
# WLED's sensor of the estimated current drawn by the strip (mA).
CURRENT_TRANSLATION_KEYS: Final = frozenset({"estimated_current"})
DEFAULT_STRIP_VOLTAGE: Final = 5.0

# ====== Batteries ======
# A battery at or below this level (%) counts as low; changeable in the panel.
DEFAULT_BATTERY_LOW: Final = 20

# ====== Energy ======
# Energy sensors integrate their power at least this often (seconds).
ENERGY_INTERVAL_SECONDS: Final = 60

# ====== Memory ======
MEMORY_DEBOUNCE_SECONDS: Final = 2.0

# ====== Messages ======
# How long one device may take to accept a message before it counts as failed.
MESSAGE_TIMEOUT_SECONDS: Final = 15.0

# ====== Tree ======
# Light platforms whose lights are LED strips rather than lamps.
STRIP_PLATFORMS: Final = frozenset({"wled"})
# Platforms whose entities aggregate others: never leaves of the tree.
EXCLUDED_PLATFORMS: Final = frozenset({"group"})
# Platforms of personal devices (phones, then health services, from the core or
# HACS): a label group reads their notification, position and battery only. The
# list cannot be complete: docs/concepts/labels.md states the limit.
PERSONAL_PLATFORMS: Final = frozenset(
    {
        "mobile_app",
        "dexcom",
        "fitbit",
        "garmin_connect",
        "google_health",
        "nightscout",
        "oura",
        "sleep_as_android",
        "whoop",
        "withings",
    }
)
# Registry changes often come in bursts (renames, device moves).
TREE_DEBOUNCE_SECONDS: Final = 1.0
