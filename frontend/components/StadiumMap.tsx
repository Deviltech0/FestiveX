"use client";
import { useEffect, useState } from "react";
import { fetchGraph } from "@/lib/api";
import { useReducedMotion } from "@/hooks/useAccessibleMode";
import { KIND_ICON, edgeFlow, pressureScale, scoreColor } from "@/lib/scoring";
import type { Graph, VenueKind, ZoneState } from "@/lib/types";

/**
 * Campus venue map with grid layout.
 *  - Background with campus grounds and walking paths.
 *  - Connecting PATHS drawn between neighbour venues.
 *  - CROWD STREAMS — organic clusters of moving dots representing foot traffic.
 *  - Every venue is a compact rounded badge: icon + name + Health Score.
 *  - CROWD SWARMS — ambient animated dots inside busy venues.
 */

// Simple deterministic PRNG to avoid hydration mismatch
function prng(seed: number) {
  const x = Math.sin(seed + 1.1) * 10000;
  return x - Math.floor(x);
}

const KIND_SIZE: Record<VenueKind, { w: number; h: number }> = {
  cricket_ground: { w: 98, h: 36 },
  football_field: { w: 92, h: 34 },
  basketball_court: { w: 90, h: 34 },
  swimming_pool: { w: 82, h: 34 },
  tennis_court: { w: 72, h: 32 },
  badminton_hall: { w: 82, h: 34 },
  athletics_track: { w: 88, h: 34 },
  indoor_arena: { w: 82, h: 34 },
  auditorium: { w: 90, h: 36 },
};

export default function StadiumMap({
  zones,
  selectedId,
  onSelect,
  youAreHereId,
}: {
  zones: ZoneState[];
  selectedId?: string;
  onSelect?: (id: string) => void;
  /** When set, renders a distinct "you are here" pin on that zone. */
  youAreHereId?: string;
}) {
  const [graph, setGraph] = useState<Graph | null>(null);
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    fetchGraph()
      .then(setGraph)
      .catch(() => {
        /* fail silently */
      });
  }, []);

  const byId: Record<string, ZoneState> = Object.fromEntries(zones.map((z) => [z.id, z]));
  const nodePos = graph
    ? Object.fromEntries(graph.nodes.map((n) => [n.id, { x: n.x, y: n.y }]))
    : Object.fromEntries(zones.map((z) => [z.id, { x: z.x, y: z.y }]));

  return (
    <svg
      viewBox="0 0 1000 1000"
      role="img"
      aria-labelledby="campus-title"
      aria-describedby="campus-desc"
    >
      <title id="campus-title">Live campus venue map</title>
      <desc id="campus-desc">
        A top-down schematic of the college campus. Each venue is a coloured badge whose fill indicates the
        current Venue Health Score: green (80 or higher) means healthy, amber (50 to 79) means watch,
        red (below 50) means action required. Size grows with utilization. Thin dashed lines show
        walking paths between neighbouring venues; animated dots represent schedule flow along
        those paths — blue for gentle flow, amber for moderate, red for heavy. A pulsing outline
        marks any venue at a critical level.
      </desc>
      <defs>
        <radialGradient id="bowl" cx="50%" cy="50%" r="60%">
          <stop offset="0%" stopColor="#1e1e2e" />
          <stop offset="70%" stopColor="#13131c" />
          <stop offset="100%" stopColor="#0a0a0f" />
        </radialGradient>
        <linearGradient id="pitch" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#16a34a" />
          <stop offset="50%" stopColor="#15803d" />
          <stop offset="100%" stopColor="#166534" />
        </linearGradient>
        <pattern id="stripes" x="0" y="0" width="48" height="48" patternUnits="userSpaceOnUse">
          <rect width="48" height="48" fill="url(#pitch)" />
          <rect x="0" width="24" height="48" fill="rgba(255,255,255,.04)" />
        </pattern>
        <filter id="drop" x="-20%" y="-20%" width="140%" height="140%">
          <feDropShadow dx="0" dy="1" stdDeviation="1.2" floodColor="#0f172a" floodOpacity="0.18" />
        </filter>
      </defs>

      {/* ---- Campus shell ---- */}
      <ellipse cx={500} cy={500} rx={470} ry={470} fill="#1a1a2e" />
      <ellipse
        cx={500}
        cy={500}
        rx={455}
        ry={455}
        fill="url(#bowl)"
        stroke="#2d2d44"
        strokeWidth={1.5}
      />
      <ellipse
        cx={500}
        cy={500}
        rx={380}
        ry={350}
        fill="none"
        stroke="rgba(255,255,255,0.06)"
        strokeWidth={1}
        strokeDasharray="2 5"
      />
      <ellipse
        cx={500}
        cy={500}
        rx={300}
        ry={260}
        fill="none"
        stroke="rgba(255,255,255,0.06)"
        strokeWidth={1}
        strokeDasharray="2 5"
      />

      {/* ---- Pitch ---- */}
      <g transform="translate(280, 360)">
        <rect width={440} height={280} rx={6} fill="url(#stripes)" stroke="#fff" strokeWidth={3} />
        <line x1={220} y1={0} x2={220} y2={280} stroke="#fff" strokeWidth={2} />
        <circle cx={220} cy={140} r={34} fill="none" stroke="#fff" strokeWidth={2} />
        <circle cx={220} cy={140} r={3} fill="#fff" />
        <rect x={0} y={70} width={60} height={140} fill="none" stroke="#fff" strokeWidth={2} />
        <rect x={380} y={70} width={60} height={140} fill="none" stroke="#fff" strokeWidth={2} />
        <text
          x={220}
          y={156}
          textAnchor="middle"
          fill="rgba(255,255,255,.65)"
          fontSize={20}
          fontWeight={700}
          letterSpacing=".2em"
        >
          PITCH
        </text>
      </g>

      {/* ---- Compass labels ---- */}
      <text
        x={500}
        y={60}
        textAnchor="middle"
        fill="#94a3b8"
        fontSize={13}
        fontWeight={600}
        letterSpacing=".3em"
      >
        N
      </text>
      <text
        x={500}
        y={955}
        textAnchor="middle"
        fill="#94a3b8"
        fontSize={13}
        fontWeight={600}
        letterSpacing=".3em"
      >
        S
      </text>
      <text
        x={45}
        y={506}
        textAnchor="middle"
        fill="#94a3b8"
        fontSize={13}
        fontWeight={600}
        letterSpacing=".3em"
      >
        W
      </text>
      <text
        x={960}
        y={506}
        textAnchor="middle"
        fill="#94a3b8"
        fontSize={13}
        fontWeight={600}
        letterSpacing=".3em"
      >
        E
      </text>

      {/* ---- Edges (paths) ---- */}
      {graph?.edges.map((e, i) => {
        const a = nodePos[e.from];
        const b = nodePos[e.to];
        if (!a || !b) return null;
        return (
          <line
            key={`edge-${i}`}
            x1={a.x}
            y1={a.y}
            x2={b.x}
            y2={b.y}
            stroke="#94a3b8"
            strokeOpacity={0.35}
            strokeWidth={1.2}
            strokeDasharray="3 4"
          />
        );
      })}

      {/* ---- Crowd Streams (Flow) ---- */}
      {!reducedMotion &&
        graph?.edges.map((e, i) => {
          const za = byId[e.from];
          const zb = byId[e.to];
          const a = nodePos[e.from];
          const b = nodePos[e.to];
          if (!a || !b) return null;

          const flow = edgeFlow(za, zb);
          if (flow < 1.5) return null;

          // Intensity buckets: 4..12 particles, faster = more flow.
          const particles = Math.min(12, Math.max(4, Math.round(flow / 4)));
          const baseDur = Math.max(1.8, 10 - flow / 8);
          const dir =
            (za?.outflow_per_min ?? 0) >= (zb?.outflow_per_min ?? 0)
              ? { fx: a.x, fy: a.y, tx: b.x, ty: b.y }
              : { fx: b.x, fy: b.y, tx: a.x, ty: a.y };

          const dx = dir.tx - dir.fx;
          const dy = dir.ty - dir.fy;
          const length = Math.sqrt(dx * dx + dy * dy) || 1;
          const nx = -dy / length;
          const ny = dx / length;

          const colour = flow > 40 ? "#dc2626" : flow > 20 ? "#d97706" : "#0284c7";

          return Array.from({ length: particles }).map((_, j) => {
            const rSeed = i * 100 + j;
            // Uniform noise spread per particle
            const noiseOffset = (prng(rSeed) - 0.5) * 2;
            const spreadAmount = noiseOffset * 10; // spread crowd 20px wide

            // Speed and size variations
            const durMod = baseDur * (1 + (prng(rSeed + 1) - 0.5) * 0.4);
            const particleR = 1.5 + prng(rSeed + 2) * 1.5;

            // Offset path by normal
            const pfx = dir.fx + nx * spreadAmount;
            const pfy = dir.fy + ny * spreadAmount;
            const ptx = dir.tx + nx * spreadAmount;
            const pty = dir.ty + ny * spreadAmount;

            return (
              <circle key={`flow-${i}-${j}`} r={particleR} fill={colour} opacity={0.85}>
                <animate
                  attributeName="cx"
                  values={`${pfx};${ptx}`}
                  dur={`${durMod}s`}
                  begin={`${prng(rSeed + 3) * durMod}s`}
                  repeatCount="indefinite"
                />
                <animate
                  attributeName="cy"
                  values={`${pfy};${pty}`}
                  dur={`${durMod}s`}
                  begin={`${prng(rSeed + 3) * durMod}s`}
                  repeatCount="indefinite"
                />
                <animate
                  attributeName="opacity"
                  values="0;0.85;0.85;0"
                  dur={`${durMod}s`}
                  begin={`${prng(rSeed + 3) * durMod}s`}
                  repeatCount="indefinite"
                />
              </circle>
            );
          });
        })}

      {/* ---- "You are here" pin ---- */}
      {youAreHereId &&
        (() => {
          const p = nodePos[youAreHereId];
          if (!p) return null;
          return (
            <g aria-label="Your current location" style={{ pointerEvents: "none" }}>
              <circle cx={p.x} cy={p.y - 40} r={10} fill="#0284c7" stroke="#fff" strokeWidth={2}>
                {!reducedMotion && (
                  <animate
                    attributeName="r"
                    values="10;13;10"
                    dur="1.8s"
                    repeatCount="indefinite"
                  />
                )}
              </circle>
              <text
                x={p.x}
                y={p.y - 36}
                textAnchor="middle"
                fill="#fff"
                fontSize={11}
                fontWeight={700}
              >
                YOU
              </text>
              <polygon
                points={`${p.x - 4},${p.y - 30} ${p.x + 4},${p.y - 30} ${p.x},${p.y - 22}`}
                fill="#0284c7"
              />
            </g>
          );
        })()}

      {/* ---- Zones ---- */}
      {zones.map((z) => {
        const size = KIND_SIZE[z.kind];
        const s = pressureScale(z);
        const w = size.w * s;
        const h = size.h * s;
        const col = scoreColor(z.score);
        const selected = selectedId === z.id;
        const x = z.x - w / 2;
        const y = z.y - h / 2;
        const pulse = z.level === "critical" && !reducedMotion;
        const isExit = false; // no exit-type venues in festival layout
        const icon = KIND_ICON[z.kind] ?? "\u25CF";

        return (
          <g
            key={z.id}
            className="zone"
            tabIndex={0}
            role="button"
            aria-label={`${z.name}. Health Score ${z.score} out of 100. ${z.level}. ${z.occupancy} of ${z.capacity} matches. ${z.wait_minutes} minute wait.`}
            onClick={() => onSelect?.(z.id)}
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                onSelect?.(z.id);
              }
            }}
          >
            {/* Ambient Crowd Swarm for Busy Venues */}
            {!reducedMotion && z.score < 80 && Array.from({ length: Math.min(12, Math.floor(z.occupancy / 50) + 4) }).map((_, j) => {
              const sr = prng(z.id.length * 10 + j);
              const angle = sr * Math.PI * 2;
              const dist = prng(sr + 1) * (w / 2 + 10);
              const driftX = Math.cos(angle) * dist;
              const driftY = Math.sin(angle) * dist;
              const r = 1 + prng(sr + 2) * 2;
              const opacDur = 2 + prng(sr + 3) * 2;

              return (
                <circle
                  key={`swarm-${z.id}-${j}`}
                  cx={z.x + driftX}
                  cy={z.y + driftY}
                  r={r}
                  fill={col.fill}
                  opacity={0}
                >
                  <animate attributeName="cx" values={`${z.x + driftX};${z.x + driftX + (prng(sr) - 0.5) * 12};${z.x + driftX}`} dur={`${opacDur * 2}s`} begin={`${sr * 5}s`} repeatCount="indefinite" />
                  <animate attributeName="cy" values={`${z.y + driftY};${z.y + driftY + (prng(sr + 1) - 0.5) * 12};${z.y + driftY}`} dur={`${opacDur * 2}s`} begin={`${sr * 5}s`} repeatCount="indefinite" />
                  <animate attributeName="opacity" values="0.1;0.6;0.1" dur={`${opacDur}s`} begin={`${sr * 5}s`} repeatCount="indefinite" />
                </circle>
              )
            })}

            {pulse && (
              <rect
                x={x - 4}
                y={y - 4}
                width={w + 8}
                height={h + 8}
                rx={10}
                fill="none"
                stroke={col.fill}
                strokeWidth={2}
                opacity={0.6}
              >
                <animate
                  attributeName="opacity"
                  values="0.7;0.05;0.7"
                  dur="1.6s"
                  repeatCount="indefinite"
                />
              </rect>
            )}
            <rect
              className="zone-hit"
              x={x}
              y={y}
              width={w}
              height={h}
              rx={8}
              fill={col.soft}
              stroke={selected ? "#0284c7" : col.fill}
              strokeWidth={selected ? 2.5 : 1.3}
              strokeDasharray={isExit ? "5 3" : undefined}
              filter="url(#drop)"
            />
            <text x={z.x - w / 2 + 10} y={y + h / 2 + 4} fontSize={13} aria-hidden>
              {icon}
            </text>
            <text
              x={z.x + 8}
              y={y + h / 2 - 2}
              textAnchor="middle"
              fill={col.ink}
              fontSize={9}
              fontWeight={600}
            >
              {z.name}
            </text>
            <text
              x={z.x + 8}
              y={y + h / 2 + 9}
              textAnchor="middle"
              fill={col.ink}
              fontSize={10}
              fontWeight={800}
            >
              {z.score}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
