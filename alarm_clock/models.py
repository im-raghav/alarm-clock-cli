"""Alarm data model and time parsing/validation."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime


class InvalidTimeFormat(ValueError):
    """Raised when a user-supplied time string isn't valid HH:MM (24h)."""


def parse_time(value: str) -> str:
    """Validate an HH:MM (24h) string and return it normalized.

    Raises InvalidTimeFormat with a message suitable for showing to a user.
    """
    try:
        parsed = datetime.strptime(value.strip(), "%H:%M")
    except ValueError:
        raise InvalidTimeFormat(
            f"'{value}' is not a valid time. Use 24h HH:MM, e.g. 07:30 or 22:15."
        )
    return parsed.strftime("%H:%M")


@dataclass
class Alarm:
    time: str
    label: str = "Alarm"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    active: bool = True
    last_fired: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "Alarm":
        return Alarm(
            time=data["time"],
            label=data.get("label", "Alarm"),
            id=data.get("id", uuid.uuid4().hex[:8]),
            created_at=data.get("created_at", ""),
            active=data.get("active", True),
            last_fired=data.get("last_fired"),
        )
