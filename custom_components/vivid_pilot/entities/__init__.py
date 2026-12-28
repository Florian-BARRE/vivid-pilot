# ====== Code Summary ======
# Public facade of the entities package: the catalog, the sync, the shared
# context, the kinds (EntityKind, the public values of the card contract) and
# the factory table (platform, kind) -> entity class.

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
from .kinds import EntityKind
from .memory_scene import MemorySceneEntity
from .notify_group import NotifyGroupEntity
from .sync import EntityFactory, EntitySync

FACTORIES: dict[tuple[str, EntityKind], EntityFactory] = {
    ("light", EntityKind.GROUP): LightGroupEntity,
    ("switch", EntityKind.GROUP): SwitchGroupEntity,
    ("scene", EntityKind.STATE): MemorySceneEntity,
    ("binary_sensor", EntityKind.ANY): AnyOnBinarySensor,
    ("binary_sensor", EntityKind.ANY_HOME): HomePresenceSensor,
    ("binary_sensor", EntityKind.ALL_HOME): HomePresenceSensor,
    ("notify", EntityKind.NOTIFY): NotifyGroupEntity,
    ("sensor", EntityKind.MEAN): ClimateSensor,
    ("sensor", EntityKind.MIN): ClimateSensor,
    ("sensor", EntityKind.MAX): ClimateSensor,
    ("sensor", EntityKind.POWER): PowerSensor,
    ("sensor", EntityKind.ENERGY): EnergySensor,
    ("sensor", EntityKind.BATTERY): BatterySensor,
    ("sensor", EntityKind.STRIP_POWER): StripPowerSensor,
}
PLATFORMS: tuple[str, ...] = ("light", "switch", "scene", "binary_sensor", "sensor", "notify")

__all__ = [
    "FACTORIES",
    "PLATFORMS",
    "DeviceSpec",
    "EntityCatalog",
    "EntityKind",
    "EntitySpec",
    "EntitySync",
    "PilotContext",
    "PilotEntity",
]
