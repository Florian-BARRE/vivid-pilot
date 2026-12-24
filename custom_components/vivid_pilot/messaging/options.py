# ====== Code Summary ======
# MessageOptions: the plain choices of the notify action (replace the previous
# message, urgent, link, picture...) written as the data the Home Assistant
# mobile app expects, for Android and iOS at once.

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class MessageOptions:
    """What the user picked besides the title and the message."""

    tag: str | None = None
    thread: str | None = None
    urgent: bool = False
    link: str | None = None
    image: str | None = None
    extra: Mapping[str, Any] = field(default_factory=dict)

    def to_data(self) -> dict[str, Any]:
        """Data of the mobile app's notify action; extra wins over the plain choices."""
        data: dict[str, Any] = {}
        if self.tag:
            data["tag"] = self.tag
        if self.thread:
            data["group"] = self.thread
        if self.urgent:
            # Android delivers at once; iOS breaks through a focus mode.
            data |= {
                "ttl": 0,
                "priority": "high",
                "push": {"interruption-level": "time-sensitive"},
            }
        if self.link:
            data |= {"clickAction": self.link, "url": self.link}
        if self.image:
            data["image"] = self.image
        return data | dict(self.extra)
