"""Cross-platform audible alert.

Uses winsound on Windows (stdlib, no extra dependency). Falls back to the
terminal bell character everywhere else so the tool still makes noise
without pulling in a third-party audio library.
"""

from __future__ import annotations

import sys
import time


def ring(times: int = 5) -> None:
    if sys.platform.startswith("win"):
        import winsound

        for _ in range(times):
            winsound.Beep(1000, 400)
            time.sleep(0.15)
    else:
        for _ in range(times):
            print("\a", end="", flush=True)
            time.sleep(0.5)
