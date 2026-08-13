"""JSON-file persistence for alarms.

A flat file under the user's home directory is enough for a single-user CLI
tool -- no database needed. Kept isolated behind load()/save() so the
storage mechanism could be swapped later without touching the CLI layer.
"""

from __future__ import annotations

import json
from pathlib import Path

from .models import Alarm

DATA_DIR = Path.home() / ".alarm_clock"
DATA_FILE = DATA_DIR / "alarms.json"


def load() -> list[Alarm]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    return [Alarm.from_dict(item) for item in raw]


def save(alarms: list[Alarm]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump([a.to_dict() for a in alarms], f, indent=2)
