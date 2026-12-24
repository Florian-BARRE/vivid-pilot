# ====== Code Summary ======
# Public facade of the entities package: the catalog, the sync, the shared
# context and the factory table (platform, kind) -> entity class.

from .aggregates import (
    AnyOnBinarySensor,
    ClimateSensor,
    PowerSensor,
    StripPowerSensor,
)
from .base import PilotContext, PilotEntity
from .battery import BatterySensor
from .catalog import DeviceSpec, EntityCatalog, EntitySpec
from .energy import EnergySensor
from .groups import LightGroupEntity, SwitchGroupEntity
from .home_presence import HomePresenceSensor
from .memory_scene import MemorySceneEntity
from .notify_group import NotifyGroupEntity
from .sync import EntityFactory, EntitySync

FACTORIES: dict[tuple[str, str], EntityFactory] = {
    ("light", "group"): LightGroupEntity,
    ("switch", "group"): SwitchGroupEntity,
    ("scene", "state"): MemorySceneEntity,
    ("binary_sensor", "any"): AnyOnBinarySensor,
    ("binary_sensor", "any_home"): HomePresenceSensor,
    ("binary_sensor", "all_home"): HomePresenceSensor,
    ("notify", "notify"): NotifyGroupEntity,
    ("sensor", "mean"): ClimateSensor,
    ("sensor", "min"): ClimateSensor,
    ("sensor", "max"): ClimateSensor,
    ("sensor", "power"): PowerSensor,
    ("sensor", "energy"): EnergySensor,
    ("sensor", "battery"): BatterySensor,
    ("sensor", "strip_power"): StripPowerSensor,
}
PLATFORMS: tuple[str, ...] = ("light", "switch", "scene", "binary_sensor", "sensor", "notify")

__all__ = [
    "FACTORIES",
    "PLATFORMS",
    "DeviceSpec",
    "EntityCatalog",
    "EntitySpec",
    "EntitySync",
    "PilotContext",
    "PilotEntity",
]
