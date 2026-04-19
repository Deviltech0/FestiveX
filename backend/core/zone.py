"""Venue domain model — the atomic unit of FestiveX's scheduling graph."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Literal

VenueKind = Literal[
    "cricket_ground", "football_field", "basketball_court",
    "swimming_pool", "tennis_court", "badminton_hall",
    "athletics_track", "indoor_arena", "auditorium",
]

# Service rates (matches served per hour) — heuristics per venue kind.
SERVICE_RATE = {
    "cricket_ground": 2.0,
    "football_field": 3.0,
    "basketball_court": 4.0,
    "swimming_pool": 6.0,
    "tennis_court": 4.0,
    "badminton_hall": 8.0,
    "athletics_track": 10.0,
    "indoor_arena": 6.0,
    "auditorium": 2.0,
}


@dataclass
class Edge:
    to: str
    walk_seconds: int


@dataclass
class Zone:
    id: str
    name: str
    kind: VenueKind
    capacity: int
    # Spatial coordinates used by the SVG map (0-1000 viewBox).
    x: float
    y: float
    is_outdoor: bool = True
    has_floodlights: bool = False
    surface: str = "grass"
    occupancy: int = 0
    inflow_rate: float = 0.0  # matches/hour (EWMA)
    outflow_rate: float = 0.0  # matches/hour (EWMA)
    neighbors: list[Edge] = field(default_factory=list)
    # last 60 occupancy samples for trend visualisation.
    history: deque[int] = field(default_factory=lambda: deque(maxlen=60))
    weather_status: str = "clear"
    is_available: bool = True
    unavailable_reason: str = ""

    @property
    def density(self) -> float:
        return self.occupancy / self.capacity if self.capacity else 0.0

    @property
    def wait_minutes(self) -> float:
        """Heuristic: active matches / service rate."""
        rate = SERVICE_RATE.get(self.kind, 4.0)
        queue = max(0, self.occupancy - int(self.capacity * 0.2))
        return round(queue / rate, 2) if rate else 0.0

    @property
    def trend(self) -> Literal["rising", "falling", "steady"]:
        delta = self.inflow_rate - self.outflow_rate
        if delta > 1.0:
            return "rising"
        if delta < -1.0:
            return "falling"
        return "steady"
