"""ParticipantAgent — participant-facing concierge.

Uses Google ADK + Gemini 3 Flash when credentials exist. The Concierge is a
top-level LlmAgent that **composes two specialist sub-agents** (RescheduleAgent
and WeatherForecastAgent) as AgentTool-style callables, plus the direct read-only
engine tools. This mirrors the winning multi-agent pattern: one agent per
concern, orchestrated by a lightweight top-level reasoner.

When ADK isn't available (no GOOGLE_API_KEY), a deterministic fallback still
calls the same sub-agent fallbacks so the UX (tool-call chips) stays intact.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from backend.agents import tools
from backend.agents.adk_runtime import build_adk_agent, reset_session, run_adk
from backend.agents.config import GEMINI_MODEL
from backend.agents.forecast_agent import fallback_forecast
from backend.agents.prompts import ATTENDEE_SYS_PROMPT
from backend.agents.routing_agent import fallback_route

# ---- sub-agent-as-tool shims -----------------------------------------------


def routing_sub_agent(kind: str, start_zone_id: str = "") -> dict[str, Any]:
    """Ask the Reschedule specialist for the best same-kind destination and walking route.

    Args:
        kind: Category to route to — "cricket_ground", "basketball_court",
            "tennis_court", "swimming_pool", "badminton_hall", "indoor_arena".
        start_zone_id: Optional venue id of where the participant currently is.
    """
    return fallback_route(kind=kind, start=start_zone_id or None)


def forecast_sub_agent(zone_id: str, horizon_minutes: int = 5) -> dict[str, Any]:
    """Ask the WeatherForecast specialist to predict a venue's Health Score N minutes ahead.

    Args:
        zone_id: The venue to forecast.
        horizon_minutes: How far ahead to predict (1-10).
    """
    return fallback_forecast(zone_id, horizon_minutes=horizon_minutes)


_attendee_tools: list[Callable[..., Any]] = [
    # sub-agents (top-level composition)
    routing_sub_agent,
    forecast_sub_agent,
    # direct engine reads (cheap lookups the model shouldn't need to delegate)
    tools.get_zone_state,
    tools.get_all_zones,
    tools.get_wait_time,
    tools.get_best_route,
    tools.forecast_zone,
]

_runner = build_adk_agent(
    name="attendee_agent",
    model=GEMINI_MODEL,
    instruction=ATTENDEE_SYS_PROMPT,
    tool_fns=_attendee_tools,
)


def reset_attendee_session(session_id: str) -> None:
    """Clear the cached ADK session so the next /attendee call starts fresh."""
    reset_session(_runner, session_id)


def build_contextual_message(message: str, location: str | None) -> str:
    """Prefix the user's question with a short machine-readable location hint."""
    if not location:
        return (
            "[Context: the participant has NOT shared their location. Answer generally, "
            "and invite them to tap a venue on the map if they want routing.]\n\n"
            f"Question: {message}"
        )
    venue_name = location
    try:
        state = tools.get_zone_state(location)
        venue_name = state["name"]
    except KeyError:
        pass
    return (
        f"[Context: the participant is currently at venue id '{location}' ({venue_name}). "
        f"Use this as the 'start_zone_id' when calling routing_sub_agent.]\n\n"
        f"Question: {message}"
    )


async def ask_attendee(
    message: str,
    location: str | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    """Return {reply, tool_calls[], engine, [error]}.

    `tool_calls` is extracted from ADK events (function_call / function_response).
    In fallback mode, it's constructed explicitly so the UI's citation chips
    render in both paths.
    """
    contextual = build_contextual_message(message, location)

    if _runner is not None:
        try:
            result = await run_adk(
                _runner,
                user_id="attendee",
                message=contextual,
                session_id=session_id,
            )
            return {
                "reply": result["reply"],
                "tool_calls": result["tool_calls"],
                "engine": "google-adk",
            }
        except Exception as e:
            fb = _fallback(message, location)
            return {
                "reply": f"(falling back) {fb['reply']}",
                "tool_calls": fb["tool_calls"],
                "engine": "fallback",
                "error": str(e),
            }
    return _fallback(message, location)


# ---- deterministic fallback reasoner ---------------------------------------

KIND_KEYWORDS = {
    "cricket_ground": ["cricket", "bat", "bowl", "wicket", "pitch"],
    "football_field": ["football", "soccer", "goal", "kick"],
    "basketball_court": ["basketball", "hoop", "dunk", "court"],
    "swimming_pool": ["swim", "pool", "dive", "water"],
    "tennis_court": ["tennis", "racket", "serve"],
    "badminton_hall": ["badminton", "shuttle", "shuttlecock"],
    "athletics_track": ["athletics", "track", "run", "sprint", "relay"],
    "indoor_arena": ["table tennis", "chess", "carrom", "indoor"],
    "auditorium": ["ceremony", "esports", "auditorium", "opening", "closing"],
}


def _infer_kind(msg: str) -> str | None:
    m = msg.lower()
    for kind, kws in KIND_KEYWORDS.items():
        if any(kw in m for kw in kws):
            return kind
    return None


def _fallback(message: str, location: str | None) -> dict[str, Any]:
    """Deterministic path — exercises the SAME sub-agent fallbacks so the UI
    sees tool chips like `routing_sub_agent()` / `forecast_sub_agent()`
    regardless of which engine served the turn."""
    calls: list[dict[str, Any]] = []

    def record(name: str, args: dict[str, Any], result: object) -> None:
        calls.append({"name": name, "args": args, "result": result})

    kind = _infer_kind(message)
    m = message.lower()

    # 1) Forecast-intent ("forecast", "in 5", "later")?
    if "forecast" in m or "in 5" in m or "later" in m:
        all_ = tools.get_all_zones()
        record("get_all_zones", {}, all_)
        worst = max(all_, key=lambda z: z["density"])
        fc = forecast_sub_agent(worst["id"], horizon_minutes=5)
        record("forecast_sub_agent", {"zone_id": worst["id"], "horizon_minutes": 5}, fc)
        return {
            "reply": (
                f"In 5 min {worst['name']} is forecast at utilization "
                f"{fc['predicted_density']:.0%} and Health Score {fc['predicted_score']}."
                f" Recommendation: {fc['recommendation']}."
            ),
            "tool_calls": calls,
            "engine": "fallback",
        }

    # 2) "how busy is X" exact-match queries.
    mzone = re.search(r"(cricket|football|basketball|swimming|tennis|badminton|athletics|indoor|auditorium)", m)
    if mzone and not kind:
        all_ = tools.get_all_zones()
        record("get_all_zones", {}, all_)
        match = next((z for z in all_ if mzone.group(0) in z["name"].lower()), None)
        if match:
            s = tools.get_zone_state(match["id"])
            record("get_zone_state", {"zone_id": match["id"]}, s)
            return {
                "reply": (
                    f"{s['name']} is {s['level']} — Health Score {s['score']}/100, "
                    f"~{s['wait_minutes']} min wait, trend {s['trend']}."
                ),
                "tool_calls": calls,
                "engine": "fallback",
            }

    # 3) Category routing via the RescheduleAgent sub-tool.
    if kind:
        route = routing_sub_agent(kind=kind, start_zone_id=location or "")
        record("routing_sub_agent", {"kind": kind, "start_zone_id": location or ""}, route)
        if route.get("error"):
            return {"reply": f"Routing error: {route['error']}", "tool_calls": calls, "engine": "fallback"}
        if not route.get("dest"):
            return {"reply": "No matching venues found.", "tool_calls": calls, "engine": "fallback"}
        dest_state = tools.get_zone_state(route["dest"])
        record("get_zone_state", {"zone_id": route["dest"]}, dest_state)
        extra = ""
        if location and route.get("eta_seconds"):
            extra = f" About {route['eta_seconds'] // 60} min walk from your spot."
        elif not location:
            extra = " (Tap a venue on the map to tell me where you are for a walking time.)"
        return {
            "reply": (
                f"Head to {dest_state['name']} — Health Score {dest_state['score']}/100, "
                f"~{dest_state['wait_minutes']} min wait ({dest_state['level']}).{extra}"
            ),
            "tool_calls": calls,
            "engine": "fallback",
        }

    # 4) Default — show overall health, invite a click.
    all_ = tools.get_all_zones()
    record("get_all_zones", {}, all_)
    avg = round(sum(z["score"] for z in all_) / len(all_)) if all_ else 0
    hottest = min(all_, key=lambda z: z["score"]) if all_ else None
    hot_s = f" Busiest venue: {hottest['name']} ({hottest['score']}/100)." if hottest else ""
    hint = "" if location else " Tap a venue on the map to tell me where you are."
    return {
        "reply": (
            f"Campus-wide Health Score is {avg}/100.{hot_s} Ask me about cricket, basketball, swimming, or any sport.{hint}"
        ),
        "tool_calls": calls,
        "engine": "fallback",
    }
