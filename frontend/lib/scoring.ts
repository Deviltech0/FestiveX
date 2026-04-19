import type { VenueKind, ZoneState } from "./types";

/** Venue Health Score colour band. Same breakpoints as the backend scoring.py. */
export function scoreBand(score: number): "good" | "ok" | "bad" {
  if (score >= 80) return "good";
  if (score >= 50) return "ok";
  return "bad";
}

export function scoreColor(score: number): { fill: string; soft: string; ink: string } {
  switch (scoreBand(score)) {
    case "good":
      return { fill: "#4ade80", soft: "rgba(74, 222, 128, 0.15)", ink: "#f1f5f9" };
    case "ok":
      return { fill: "#fbbf24", soft: "rgba(251, 191, 36, 0.15)", ink: "#f1f5f9" };
    default:
      return { fill: "#f87171", soft: "rgba(248, 113, 113, 0.15)", ink: "#f1f5f9" };
  }
}

export const KIND_ICON: Record<VenueKind, string> = {
  cricket_ground: "\u{1F3CF}",     // 🏏
  football_field: "\u{26BD}",      // ⚽
  basketball_court: "\u{1F3C0}",   // 🏀
  swimming_pool: "\u{1F3CA}",      // 🏊
  tennis_court: "\u{1F3BE}",       // 🎾
  badminton_hall: "\u{1F3F8}",     // 🏸
  athletics_track: "\u{1F3C3}",    // 🏃
  indoor_arena: "\u{1F3DF}",       // 🏟
  auditorium: "\u{1F3AD}",         // 🎭
};

/**
 * Scale factor applied to a venue badge's dimensions based on occupancy
 * pressure. Clamped so the badge never grows or shrinks by more than ~30%.
 */
export function pressureScale(z: Pick<ZoneState, "occupancy" | "capacity">): number {
  const ratio = Math.min(1.25, z.occupancy / Math.max(z.capacity, 1));
  return 0.85 + 0.25 * ratio;
}

/** Combined flow magnitude for an edge (used to drive particle density/speed). */
export function edgeFlow(a?: ZoneState, b?: ZoneState): number {
  if (!a || !b) return 0;
  return (a.outflow_per_min + b.inflow_per_min + a.inflow_per_min + b.outflow_per_min) / 4;
}
