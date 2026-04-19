r"""Default college campus festival venue topology used by the demo.

Spatial layout (SVG viewBox 0..1000 x 0..1000), arranged as a campus map:

    Top row     : Cricket Ground, Football Fields, Athletics Track
    Middle row  : Basketball Courts, Swimming Pool, Tennis Courts
    Bottom row  : Badminton Hall, Indoor Arena, Auditorium

Edges (neighbors) connect venues by walking paths across the campus.
"""

from __future__ import annotations

from typing import cast

from backend.core.zone import Edge, Zone, VenueKind


def default_stadium() -> list[Zone]:
    """Build and return the default college fest campus venue list."""

    def v(
        id_: str, name: str, kind: str, cap: int, x: float, y: float,
        neigh: list[tuple[str, int]], *, outdoor: bool = True,
        floodlights: bool = False, surface: str = "grass",
    ) -> Zone:
        return Zone(
            id=id_,
            name=name,
            kind=cast(VenueKind, kind),
            capacity=cap,
            x=x,
            y=y,
            is_outdoor=outdoor,
            has_floodlights=floodlights,
            surface=surface,
            neighbors=[Edge(to=t, walk_seconds=s) for t, s in neigh],
        )

    zones = [
        # --- OUTDOOR VENUES (top row) ---
        v("cricket_main", "Main Cricket Ground", "cricket_ground", 200, 250, 150,
          [("football_a", 120), ("athletics", 180), ("basketball_1", 90), ("swimming", 150)],
          floodlights=True),
        v("football_a", "Football Field A", "football_field", 150, 500, 100,
          [("cricket_main", 120), ("football_b", 60), ("athletics", 90), ("basketball_2", 100)]),
        v("football_b", "Football Field B", "football_field", 150, 700, 100,
          [("football_a", 60), ("athletics", 120), ("tennis_1", 80), ("basketball_3", 110)]),
        v("athletics", "Athletics Track", "athletics_track", 300, 850, 200,
          [("football_b", 120), ("cricket_main", 180), ("tennis_1", 90), ("tennis_2", 90)]),

        # --- MIDDLE ROW ---
        v("basketball_1", "Basketball Court 1", "basketball_court", 80, 150, 400,
          [("cricket_main", 90), ("basketball_2", 40), ("swimming", 70), ("badminton", 80)],
          outdoor=False, surface="hardwood"),
        v("basketball_2", "Basketball Court 2", "basketball_court", 80, 300, 400,
          [("basketball_1", 40), ("basketball_3", 40), ("football_a", 100), ("swimming", 60)],
          outdoor=False, surface="hardwood"),
        v("basketball_3", "Basketball Court 3", "basketball_court", 80, 450, 400,
          [("basketball_2", 40), ("football_b", 110), ("swimming", 80), ("indoor_arena", 90)],
          outdoor=False, surface="hardwood"),
        v("swimming", "Swimming Pool", "swimming_pool", 100, 500, 500,
          [("basketball_2", 60), ("basketball_3", 80), ("tennis_1", 100), ("indoor_arena", 70)],
          surface="water"),
        v("tennis_1", "Tennis Court 1", "tennis_court", 40, 650, 400,
          [("tennis_2", 30), ("tennis_3", 30), ("athletics", 90), ("swimming", 100), ("football_b", 80)],
          surface="clay"),
        v("tennis_2", "Tennis Court 2", "tennis_court", 40, 750, 400,
          [("tennis_1", 30), ("tennis_3", 30), ("tennis_4", 30), ("athletics", 90)],
          surface="clay"),
        v("tennis_3", "Tennis Court 3", "tennis_court", 40, 650, 520,
          [("tennis_1", 30), ("tennis_2", 30), ("tennis_4", 30), ("indoor_arena", 60)],
          surface="clay"),
        v("tennis_4", "Tennis Court 4", "tennis_court", 40, 750, 520,
          [("tennis_2", 30), ("tennis_3", 30), ("indoor_arena", 80)],
          surface="clay"),

        # --- BOTTOM ROW (indoor venues) ---
        v("badminton", "Badminton Hall", "badminton_hall", 120, 200, 700,
          [("basketball_1", 80), ("basketball_2", 100), ("indoor_arena", 70), ("auditorium", 90)],
          outdoor=False, surface="synthetic"),
        v("indoor_arena", "Indoor Arena", "indoor_arena", 160, 500, 750,
          [("badminton", 70), ("swimming", 70), ("basketball_3", 90), ("tennis_3", 60), ("auditorium", 50)],
          outdoor=False, surface="synthetic"),
        v("auditorium", "Main Auditorium", "auditorium", 500, 800, 800,
          [("indoor_arena", 50), ("badminton", 90), ("tennis_4", 100)],
          outdoor=False, surface="concrete"),

        # --- Additional outdoor venues ---
        v("cricket_practice", "Cricket Practice Nets", "cricket_ground", 60, 100, 250,
          [("cricket_main", 40), ("basketball_1", 70)]),
        v("football_practice", "Football Practice Ground", "football_field", 80, 900, 350,
          [("athletics", 60), ("tennis_2", 70)]),
    ]
    return zones
