"""Event generator that drives the demo festival.

Runs a compressed 3-day festival cycle in ~6 real minutes:
    day_1 (0-2 min)  : Morning matches start, afternoon rain event hits outdoor venues.
    day_2 (2-4 min)  : Rescheduled matches from Day 1, player conflicts emerge.
    day_3 (4-6 min)  : Finals day, heavy schedule pressure, closing ceremony.

The `chaos` slider (0..1) injects extra random weather events for live demos.
"""

from __future__ import annotations

import asyncio
import contextlib
import random
import time
from dataclasses import dataclass
from typing import Final

from backend.core.engine import CrowdFlowEngine

# ---- Phase timing ----------------------------------------------------------
PHASE_DURATION_SEC: Final[int] = 120

PHASES: Final[list[tuple[str, int]]] = [
    ("day_1", PHASE_DURATION_SEC),
    ("day_2", PHASE_DURATION_SEC),
    ("day_3", PHASE_DURATION_SEC),
]

# ---- Simulator inner loop tick ---------------------------------------------
STEP_INTERVAL_SEC: Final[float] = 1.0

# ---- Background noise probability (per step) -------------------------------
BACKGROUND_MOVE_PROB: Final[float] = 0.5

# ---- Chaos slider — spike magnitude bounds
CHAOS_SPIKE_MIN: Final[int] = 10
CHAOS_SPIKE_MAX: Final[int] = 40


@dataclass
class SimState:
    phase: str
    elapsed: float
    chaos: float


class Simulator:
    """Drives a compressed 3-day festival cycle over the Schedule Engine.

    Not thread-safe — meant to run on a single asyncio event loop. Lifecycle
    is start/stop; each tick injects phase-appropriate match load into the
    engine, optionally amplified by the `chaos` slider (weather severity).
    """

    def __init__(self, engine: CrowdFlowEngine, *, seed: int = 42) -> None:
        self.engine = engine
        self.rng = random.Random(seed)
        self.chaos = 0.0
        self._task: asyncio.Task[None] | None = None
        self._start_ts = 0.0

    # --- lifecycle -----------------------------------------------------
    def start(self) -> None:
        if self._task and not self._task.done():
            return
        self._start_ts = time.monotonic()
        self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task
            self._task = None

    def state(self) -> SimState:
        elapsed = time.monotonic() - self._start_ts if self._start_ts else 0.0
        return SimState(phase=self._phase_for(elapsed), elapsed=elapsed, chaos=self.chaos)

    def _phase_for(self, elapsed: float) -> str:
        t = 0.0
        for name, dur in PHASES:
            if elapsed < t + dur:
                return name
            t += dur
        return "post"

    # --- main loop -----------------------------------------------------
    async def _run(self) -> None:
        try:
            while True:
                await self._step()
                await self.engine.tick()
                await asyncio.sleep(STEP_INTERVAL_SEC)
        except asyncio.CancelledError:
            return

    async def _step(self) -> None:
        phase = self.state().phase
        eng = self.engine
        z = eng.zones
        r = self.rng

        # Base background noise: small cross-movement everywhere.
        if r.random() < BACKGROUND_MOVE_PROB:
            zone_list = list(z.values())
            if len(zone_list) >= 2:
                a, b = r.sample(zone_list, 2)
                if a.occupancy > 2 and self._is_reachable(a.id, b.id):
                    await eng.move(a.id, b.id, n=r.randint(1, 3))

        if phase == "day_1":
            # Morning: Cricket, Football, Athletics matches start
            await self._enter("cricket_main", r.randint(15, 35))
            await self._enter("football_a", r.randint(12, 28))
            await self._enter("football_b", r.randint(8, 18))
            await self._enter("athletics", r.randint(10, 25))
            await self._enter("basketball_1", r.randint(8, 15))
            await self._enter("basketball_2", r.randint(5, 12))

            # Afternoon: Rain event hits outdoor venues (pressure builds)
            elapsed = self.state().elapsed
            if elapsed > 60:  # second half of Day 1
                # Rain pressure on outdoor venues
                await self._enter("cricket_main", r.randint(20, 40))
                await self._enter("tennis_1", r.randint(10, 20))
                await self._enter("tennis_2", r.randint(8, 15))
                # Indoor venues absorb overflow
                await self._route("cricket_main", "indoor_arena", r.randint(10, 25))
                await self._route("tennis_1", "badminton", r.randint(5, 15))
                await self._route("athletics", "indoor_arena", r.randint(8, 18))

        elif phase == "day_2":
            # Rescheduled matches from Day 1 + new ones
            await self._enter("cricket_main", r.randint(10, 20))
            await self._enter("swimming", r.randint(12, 25))
            await self._enter("basketball_1", r.randint(15, 30))
            await self._enter("basketball_2", r.randint(15, 30))
            await self._enter("basketball_3", r.randint(10, 20))
            await self._enter("badminton", r.randint(12, 22))
            await self._enter("tennis_3", r.randint(8, 15))
            await self._enter("tennis_4", r.randint(8, 15))

            # Player conflict scenario — double-booked participants
            # (pressure shows as simultaneous high load on multiple venues)
            elapsed = self.state().elapsed - PHASE_DURATION_SEC
            if elapsed > 40 and elapsed < 90:
                await self._enter("basketball_2", r.randint(20, 35))
                await self._enter("indoor_arena", r.randint(15, 30))
                # Some drain as conflicts resolve
                await self._route("basketball_2", "basketball_3", r.randint(5, 12))

        elif phase == "day_3":
            # Finals day — heavy schedule pressure
            await self._enter("cricket_main", r.randint(25, 50))
            await self._enter("football_a", r.randint(20, 40))
            await self._enter("basketball_1", r.randint(20, 35))
            await self._enter("swimming", r.randint(15, 30))
            await self._enter("badminton", r.randint(15, 25))
            await self._enter("tennis_1", r.randint(10, 20))
            await self._enter("athletics", r.randint(15, 30))
            await self._enter("indoor_arena", r.randint(10, 20))

            # Closing ceremony preparation — everyone moves to auditorium
            elapsed = self.state().elapsed - 2 * PHASE_DURATION_SEC
            if elapsed > 80:
                for vid in ("cricket_main", "football_a", "basketball_1", "swimming", "athletics"):
                    if vid in z:
                        await self._route(vid, "auditorium", r.randint(15, 35))
                await self._enter("auditorium", r.randint(30, 60))

        # Chaos injection — random weather/schedule pressure somewhere.
        if self.chaos > 0 and r.random() < self.chaos:
            chaos_zone = r.choice(list(z.values()))
            await self._enter(chaos_zone.id, r.randint(CHAOS_SPIKE_MIN, CHAOS_SPIKE_MAX))

    # --- helpers -------------------------------------------------------
    async def _enter(self, zone_id: str, n: int) -> None:
        if zone_id in self.engine.zones:
            await self.engine.enter(zone_id, n)

    async def _route(self, src: str, dst: str, n: int) -> None:
        if src not in self.engine.zones or dst not in self.engine.zones:
            return
        if self.engine.zones[src].occupancy <= 0:
            return
        await self.engine.move(src, dst, n)

    def _is_reachable(self, a: str, b: str) -> bool:
        if a not in self.engine.zones:
            return False
        return any(e.to == b for e in self.engine.zones[a].neighbors)
