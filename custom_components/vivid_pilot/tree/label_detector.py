# ====== Code Summary ======
# LabelDetector: guesses the category of an entity inside a label group. Same
# rules as in a room (CategoryDetector), plus what only makes sense in a label
# group: notification and position entities. Personal devices (phones) give
# their notification, position and battery only: whatever else a phone
# reports, health data included, is never read.

from __future__ import annotations

from homeassistant.helpers import entity_registry as er

from .categories import Category
from .detector import CategoryDetector, Detection

LABEL_DOMAINS: dict[str, Category] = {
    "notify": Category.NOTIFY,
    "device_tracker": Category.TRACKER,
}
PERSONAL_CATEGORIES: frozenset[Category] = frozenset(
    {Category.NOTIFY, Category.TRACKER, Category.BATTERY, Category.IGNORED}
)


class LabelDetector:
    """Map an entity registry entry to a category of a label group."""

    def __init__(self, detector: CategoryDetector, personal_platforms: frozenset[str]) -> None:
        self._detector = detector
        self._personal_platforms = personal_platforms

    def is_candidate(self, entry: er.RegistryEntry) -> bool:
        """Like in a room, plus trackers, which integrations file as diagnostic."""
        if entry.domain in LABEL_DOMAINS:
            return self._detector.is_usable(entry)
        return self._detector.is_candidate(entry)

    def is_personal(self, platform: str) -> bool:
        """True for the platform of someone's phone."""
        return platform in self._personal_platforms

    def allows(self, platform: str, category: Category) -> bool:
        """False for what a personal device must not share, even set by hand."""
        return not self.is_personal(platform) or category in PERSONAL_CATEGORIES

    def detect(self, entry: er.RegistryEntry) -> Detection | None:
        """Return the category of a candidate entity, or None if it has none."""
        category = LABEL_DOMAINS.get(entry.domain)
        if category is not None:
            return Detection(category, entry.domain)
        return self._detector.detect(entry)
