"""Venue Health Score + lightweight trend-based forecasting.

The Venue Health Score collapses utilization, weather impact, conflict count,
and availability into one 0–100 number per venue. Higher = healthier.
The formula is intentionally simple and explainable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from .zone import Zone

# ---- Scoring weights (sum to 100 by design) --------------------------------
UTILIZATION_WEIGHT: Final[int] = 40
WEATHER_WEIGHT: Final[int] = 25
CONFLICT_WEIGHT: Final[int] = 25
AVAILABILITY_WEIGHT: Final[int] = 10

# ---- Clamp bounds — contributions pin at 1.0 beyond these -------------------
DENSITY_CLAMP: Final[float] = 1.5  # density / DENSITY_CLAMP -> [0, 1]
WAIT_MINUTES_CLAMP: Final[int] = 15
PRESSURE_UNITS_PER_MIN: Final[int] = 60  # convert per-second flow to per-minute pressure

# ---- Congestion bands (see congestion_level) -------------------------------
CRITICAL_DENSITY: Final[float] = 0.95
CONGESTED_DENSITY: Final[float] = 0.85
BUILDING_DENSITY: Final[float] = 0.6

# ---- Forecast saturation ceiling -------------------------------------------
FORECAST_SATURATION_MULTIPLIER: Final[float] = 1.3


@dataclass
class ForecastResult:
    horizon_minutes: int
    predicted_occupancy: int
    predicted_density: float
    predicted_score: int


def crowd_flow_score(z: Zone) -> int:
    """Return an integer 0..100 — higher is healthier."""
    # Utilization component
    d = min(z.density, DENSITY_CLAMP) / DENSITY_CLAMP

    # Weather component — penalty for rain on outdoor venues
    weather_penalty = 0.0
    if z.is_outdoor and z.weather_status in ("rain", "heavy_rain", "storm"):
        weather_penalty = {"rain": 0.4, "heavy_rain": 0.7, "storm": 1.0}.get(z.weather_status, 0.0)

    # Conflict/pressure component
    pressure_raw = max(0.0, z.inflow_rate - z.outflow_rate) / max(z.capacity, 1) * PRESSURE_UNITS_PER_MIN
    pressure = min(pressure_raw, 1.0)

    # Availability component
    avail = 0.0 if z.is_available else 1.0

    score = (
        100
        - UTILIZATION_WEIGHT * d
        - WEATHER_WEIGHT * weather_penalty
        - CONFLICT_WEIGHT * pressure
        - AVAILABILITY_WEIGHT * avail
    )
    return max(0, min(100, round(score)))


def congestion_level(z: Zone) -> str:
    """Four-band classifier used for colour bands and alerts."""
    if not z.is_available:
        return "critical"
    d = z.density
    rising = z.inflow_rate > z.outflow_rate
    if d > CRITICAL_DENSITY and rising:
        return "critical"
    if d > CONGESTED_DENSITY:
        return "congested"
    if d > BUILDING_DENSITY and rising:
        return "building"
    return "calm"


def forecast(z: Zone, horizon_minutes: int = 2) -> ForecastResult:
    """Extrapolate occupancy using current EWMA inflow/outflow.

    Clamped to [0, FORECAST_SATURATION_MULTIPLIER * capacity] — beyond that the
    venue is saturated.
    """
    delta_per_min = z.inflow_rate - z.outflow_rate
    predicted_occ = int(z.occupancy + delta_per_min * horizon_minutes)
    predicted_occ = max(
        0,
        min(int(z.capacity * FORECAST_SATURATION_MULTIPLIER), predicted_occ),
    )
    predicted_density = predicted_occ / z.capacity if z.capacity else 0.0
    # Build a temporary venue snapshot to reuse scoring logic.
    shadow = Zone(
        id=z.id,
        name=z.name,
        kind=z.kind,
        capacity=z.capacity,
        x=z.x,
        y=z.y,
        occupancy=predicted_occ,
        inflow_rate=z.inflow_rate,
        outflow_rate=z.outflow_rate,
        neighbors=z.neighbors,
        is_outdoor=z.is_outdoor,
        weather_status=z.weather_status,
        is_available=z.is_available,
    )
    return ForecastResult(
        horizon_minutes=horizon_minutes,
        predicted_occupancy=predicted_occ,
        predicted_density=round(predicted_density, 3),
        predicted_score=crowd_flow_score(shadow),
    )
