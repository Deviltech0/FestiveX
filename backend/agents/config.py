"""Central agent configuration.

One place to pin the Gemini model + any future agent-wide knobs. All 5
specialists import `GEMINI_MODEL` from here so switching models is a single
env var away.

Default: `gemini-3-flash-preview` — Google's newest-generation Flash SKU.

Override via `FESTIVEX_GEMINI_MODEL` (e.g. `gemini-2.5-flash`,
`gemini-3.1-flash-lite-preview`, `gemini-2.5-pro`). No rebuild required.
"""

from __future__ import annotations

import os
from typing import Final

GEMINI_MODEL: str = os.environ.get(
    "FESTIVEX_GEMINI_MODEL",
    os.environ.get("OPTIMFLOW_GEMINI_MODEL", "gemini-3-flash-preview"),
)

# ---- Forecast recommendation thresholds -----------------------------------
SCORE_INTERVENE_THRESHOLD: Final[int] = 50
SCORE_MONITOR_THRESHOLD: Final[int] = 75
