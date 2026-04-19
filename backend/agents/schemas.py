"""Typed output schemas for every FestiveX agent.

These Pydantic models double as:
  - The `response_schema` passed to Gemini via ADK's GenerationConfig —
    Gemini is forced to emit JSON matching the schema.
  - The public contract for `/api/agent/*` endpoints (they're the return types
    in OpenAPI).
  - The validation layer for fallback-path outputs.

Keep them small and stable — schema drift between model + engine breaks the
grounded-tool discipline.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

# ----------------------------------------------------------------------------
# Ops — action plans emitted by the Orchestrator.
# ----------------------------------------------------------------------------

ActionType = Literal[
    "reschedule",
    "postpone",
    "venue_swap",
    "time_swap",
    "cancel",
    "monitor",
]


class OpsAction(BaseModel):
    """A single intervention the Orchestrator proposes."""

    type: ActionType
    target: str = Field(min_length=1, max_length=64, description="Venue id the action applies to.")
    eta_minutes: int = Field(ge=0, le=30, description="Expected time-to-effect in minutes.")
    rationale: str = Field(
        min_length=1, max_length=240, description="One-sentence justification grounded in a tool result."
    )


class OpsPlan(BaseModel):
    """Structured response the Orchestrator returns to the Coordinator console."""

    situation: str = Field(min_length=1, max_length=240, description="One-sentence summary of current state.")
    root_cause: str = Field(
        min_length=1, max_length=240, description="One-sentence cause statement grounded in live numbers."
    )
    actions: list[OpsAction] = Field(
        default_factory=list,
        max_length=4,
        description="Ordered list of up to 4 interventions; each must cite a tool result.",
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        default=0.8,
        description="Model's self-reported confidence in the plan, 0.0-1.0.",
    )


# ----------------------------------------------------------------------------
# Forecast — WeatherForecastAgent sub-call.
# ----------------------------------------------------------------------------


class ForecastReport(BaseModel):
    """Output of the WeatherForecastAgent — strictly grounded in engine-forecast numbers."""

    zone_id: str = Field(description="The venue being forecast.")
    horizon_minutes: int = Field(
        ge=1,
        le=15,
        description="Minutes into the future the prediction covers.",
    )
    predicted_occupancy: int = Field(
        ge=0,
        description="Occupancy predicted by the engine at horizon.",
    )
    predicted_density: float = Field(
        ge=0.0,
        description="Predicted density (occupancy / capacity).",
    )
    predicted_score: int = Field(
        ge=0,
        le=100,
        description="Predicted Venue Health Score at horizon (0-100, higher is healthier).",
    )
    recommendation: Literal["hold", "monitor", "intervene"] = Field(
        default="monitor",
        description=(
            "Action band derived from predicted_score: < "
            "SCORE_INTERVENE_THRESHOLD -> intervene, "
            "< SCORE_MONITOR_THRESHOLD -> monitor, otherwise hold."
        ),
    )


# ----------------------------------------------------------------------------
# Route — RescheduleAgent sub-call.
# ----------------------------------------------------------------------------


class RouteReply(BaseModel):
    """Output of the RescheduleAgent — a picked destination venue plus a route."""

    start: str = Field(description="Source venue id (may be empty when no start was provided).")
    dest: str = Field(description="Chosen destination venue id.")
    path: list[str] = Field(
        default_factory=list,
        description="Ordered list of venue ids walked from start to dest.",
    )
    eta_seconds: int = Field(ge=0, default=0, description="Total walking time in seconds.")
    score_avg: int = Field(
        ge=0,
        le=100,
        default=0,
        description="Mean Venue Health Score along the path (higher = more comfortable walk).",
    )
    mode: Literal["time", "comfort"] = Field(
        default="comfort",
        description="Route optimisation mode used to produce `path`.",
    )
    error: str | None = Field(
        default=None,
        description="Non-null when no valid route was found (e.g. 'no_cricket_ground_venues').",
    )


# ----------------------------------------------------------------------------
# Safety — ConflictDetectorAgent report.
# ----------------------------------------------------------------------------


class SafetyFlag(BaseModel):
    """A single flagged venue in a ConflictReport."""

    zone_id: str = Field(description="Venue currently at elevated risk.")
    level: Literal["calm", "building", "congested", "critical"] = Field(
        description="Congestion band — only `congested` / `critical` should be flagged.",
    )
    score: int = Field(ge=0, le=100, description="Current Venue Health Score.")
    reason: str = Field(
        max_length=240,
        description="Human-readable cause citing utilization / weather / conflict / trend.",
    )


class SafetyReport(BaseModel):
    """Output of the ConflictDetectorAgent — campus-wide risk triage for the Orchestrator."""

    critical_count: int = Field(
        ge=0,
        description="Count of venues with level=critical at report time.",
    )
    congested_count: int = Field(
        ge=0,
        description="Count of venues with level=congested at report time.",
    )
    flags: list[SafetyFlag] = Field(
        default_factory=list,
        max_length=10,
        description="Up to 10 worst-score venues, sorted ascending by score.",
    )


# ----------------------------------------------------------------------------
# Comms — NotificationAgent draft output.
# ----------------------------------------------------------------------------


class CommsDraft(BaseModel):
    """Output of the NotificationAgent — drafted copy for a notification channel."""

    channel: Literal["push", "tannoy", "digital_signage"] = Field(
        description=(
            "Delivery channel: `push` (FCM), `tannoy` (PA text), "
            "`digital_signage` (big-screen banner)."
        ),
    )
    audience_zone_id: str = Field(description="Venue the message targets — defines the audience.")
    title: str = Field(
        min_length=1,
        max_length=80,
        description="Short headline; first 80 chars shown on tickers + push previews.",
    )
    body: str = Field(
        min_length=1,
        max_length=240,
        description="Main message copy; push notifications truncate at ~150 chars on Android.",
    )
    severity: Literal["info", "warn", "critical"] = Field(
        default="info",
        description="Drives iconography/colour and push priority on the client.",
    )
