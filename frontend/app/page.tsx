"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import "./landing.css";

/* ─── Animated counter for hero stats ─── */
function AnimatedNumber({ target, suffix = "" }: { target: number; suffix?: string }) {
  const [val, setVal] = useState(0);
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const observer = new IntersectionObserver(
      ([e]) => {
        if (!e.isIntersecting) return;
        let start = 0;
        const step = Math.max(1, Math.floor(target / 40));
        const id = setInterval(() => {
          start += step;
          if (start >= target) { start = target; clearInterval(id); }
          setVal(start);
        }, 30);
        observer.disconnect();
      },
      { threshold: 0.3 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, [target]);
  return <span ref={ref}>{val}{suffix}</span>;
}

/* ─── Floating particle dots for hero background ─── */
function Particles() {
  return (
    <div className="particles" aria-hidden>
      {Array.from({ length: 24 }).map((_, i) => (
        <span
          key={i}
          className="particle"
          style={{
            left: `${Math.random() * 100}%`,
            top: `${Math.random() * 100}%`,
            animationDelay: `${Math.random() * 6}s`,
            animationDuration: `${4 + Math.random() * 6}s`,
            width: `${3 + Math.random() * 5}px`,
            height: `${3 + Math.random() * 5}px`,
            opacity: 0.15 + Math.random() * 0.25,
          }}
        />
      ))}
    </div>
  );
}

const AGENTS = [
  { icon: "🔍", name: "ConflictDetector", desc: "Scans all venues every tick. Flags double-bookings, overloads, and rising pressure before they escalate." },
  { icon: "🌦️", name: "WeatherForecast", desc: "Predicts outdoor venue conditions 5 minutes ahead. Triggers proactive rescheduling for rain events." },
  { icon: "🔄", name: "RescheduleAgent", desc: "Finds the best alternative venue by Health Score, computes walking routes, confirms capacity." },
  { icon: "📢", name: "NotificationAgent", desc: "Drafts context-aware messages for push, PA, and signage — every affected team knows where to go." },
  { icon: "🎯", name: "FestOrchestrator", desc: "Top-level coordinator that composes all 4 specialists, producing a structured resolution plan." },
];

const VENUES = [
  { emoji: "🏏", name: "Cricket Ground", tag: "Outdoor · Weather-sensitive" },
  { emoji: "⚽", name: "Football Field", tag: "Outdoor · Multi-pitch" },
  { emoji: "🏀", name: "Basketball Court", tag: "Indoor · High throughput" },
  { emoji: "🏊", name: "Swimming Pool", tag: "Timed events · Relays" },
  { emoji: "🎾", name: "Tennis Court", tag: "Outdoor · Clay surface" },
  { emoji: "🏸", name: "Badminton Hall", tag: "Indoor · Rain fallback" },
  { emoji: "🏃", name: "Athletics Track", tag: "Outdoor · Relay finals" },
  { emoji: "🏟", name: "Indoor Arena", tag: "Multi-purpose · Overflow" },
  { emoji: "🎭", name: "Auditorium", tag: "Ceremonies · Esports" },
];

const SCORE_BANDS = [
  { range: "80 – 100", label: "Healthy", color: "#16a34a", bg: "rgba(22,163,74,0.12)", desc: "Plenty of availability, low utilization, no weather impact." },
  { range: "50 – 79", label: "Watch", color: "#d97706", bg: "rgba(217,119,6,0.12)", desc: "Utilization climbing or weather is a concern. Reschedule candidate." },
  { range: "0 – 49", label: "Action", color: "#dc2626", bg: "rgba(220,38,38,0.12)", desc: "Overloaded or weather-impacted. Coordinator proposes venue swaps." },
];

export default function WelcomePage() {
  const [heroVisible, setHeroVisible] = useState(false);
  useEffect(() => { setHeroVisible(true); }, []);

  return (
    <main className="landing">
      {/* ═══════════ HERO ═══════════ */}
      <section className={`hero-section ${heroVisible ? "visible" : ""}`}>
        <Particles />
        <div className="hero-glow" aria-hidden />
        <div className="hero-content">
          <div className="hero-badge">
            <span className="hero-badge-dot" />
            Powered by Google ADK + Gemini 3 Flash
          </div>
          <h1 className="hero-title">
            <span className="hero-gradient">FestiveX</span>
            <br />
            <span className="hero-sub">AI-Powered Festival Scheduling</span>
          </h1>
          <p className="hero-desc">
            The intelligent scheduling assistant for college multi-sport festivals.
            Five AI agents detect conflicts, forecast weather, reschedule matches,
            and keep your fest running — <em>automatically</em>.
          </p>
          <div className="hero-cta">
            <Link href="/map" className="cta-primary">
              <span className="cta-icon">🗺️</span>
              Open Campus Map
              <span className="cta-arrow">→</span>
            </Link>
            <Link href="/chat" className="cta-secondary">
              <span className="cta-icon">💬</span>
              Try the Concierge
            </Link>
            <Link href="/ops" className="cta-ghost">
              Coordinator Console
            </Link>
          </div>
          <div className="hero-stats">
            <div className="stat">
              <span className="stat-num"><AnimatedNumber target={17} /></span>
              <span className="stat-label">Live Venues</span>
            </div>
            <div className="stat-divider" />
            <div className="stat">
              <span className="stat-num"><AnimatedNumber target={5} /></span>
              <span className="stat-label">AI Agents</span>
            </div>
            <div className="stat-divider" />
            <div className="stat">
              <span className="stat-num"><AnimatedNumber target={3} /></span>
              <span className="stat-label">Day Simulation</span>
            </div>
            <div className="stat-divider" />
            <div className="stat">
              <span className="stat-num"><AnimatedNumber target={100} suffix="%" /></span>
              <span className="stat-label">Autonomous</span>
            </div>
          </div>
        </div>
      </section>

      {/* ═══════════ HOW IT WORKS ═══════════ */}
      <section className="section">
        <div className="section-inner">
          <h2 className="section-title">
            <span className="section-tag">How it works</span>
            Closed-loop scheduling in 3 steps
          </h2>
          <div className="steps-grid">
            <div className="step-card">
              <div className="step-num">01</div>
              <h3>Watch the campus map</h3>
              <p>
                Every venue is a coloured badge. Green = healthy, amber = watch, red = action needed.
                The <b>Venue Health Score</b> combines utilization, weather impact, schedule pressure and availability.
              </p>
              <div className="step-hint">
                💡 Click or tab a venue to pin it and see full details.
              </div>
            </div>
            <div className="step-card">
              <div className="step-num">02</div>
              <h3>Ask the concierge</h3>
              <p>
                Tap a venue to set <em>where you are</em>, then ask questions like
                <span className="code-tag">&quot;Where can I play basketball?&quot;</span> or
                <span className="code-tag">&quot;Is the cricket ground free?&quot;</span>.
                Every reply is grounded in live tool calls.
              </p>
              <div className="step-hint">
                🎯 The agent never invents numbers — it always queries the schedule engine first.
              </div>
            </div>
            <div className="step-card">
              <div className="step-num">03</div>
              <h3>Run the coordinator</h3>
              <p>
                Sign in as staff (<span className="code-tag">ops</span> / <span className="code-tag">ops-demo</span>),
                drag the <b>Chaos</b> slider, then hit <b>Propose Actions</b>. The coordinator returns
                a structured JSON plan with situation, root cause, and concrete actions.
              </p>
              <div className="step-hint">
                🔁 Apply an action and watch the map react on the next tick.
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ═══════════ AGENTS ═══════════ */}
      <section className="section section-dark">
        <div className="section-inner">
          <h2 className="section-title light">
            <span className="section-tag">Multi-Agent Architecture</span>
            5 specialized AI agents working together
          </h2>
          <div className="agents-grid">
            {AGENTS.map((a) => (
              <div key={a.name} className="agent-card">
                <div className="agent-icon">{a.icon}</div>
                <div className="agent-name">{a.name}</div>
                <p className="agent-desc">{a.desc}</p>
              </div>
            ))}
          </div>
          <div className="pipeline-banner">
            <span className="pipeline-flow">
              ConflictDetector → WeatherForecast → RescheduleAgent → NotificationAgent
            </span>
            <span className="pipeline-sub">Orchestrated by FestOrchestrator on every tick</span>
          </div>
        </div>
      </section>

      {/* ═══════════ HEALTH SCORE ═══════════ */}
      <section className="section">
        <div className="section-inner">
          <h2 className="section-title">
            <span className="section-tag">Venue Health Score</span>
            How to read the map
          </h2>
          <div className="score-grid">
            {SCORE_BANDS.map((b) => (
              <div key={b.label} className="score-card" style={{ borderColor: b.color }}>
                <div className="score-range" style={{ background: b.bg, color: b.color }}>{b.range}</div>
                <div className="score-label" style={{ color: b.color }}>{b.label}</div>
                <p className="score-desc">{b.desc}</p>
              </div>
            ))}
          </div>
          <div className="score-formula">
            <span className="formula-tag">Formula</span>
            <code>Health = Utilization(40%) + Weather(20%) + Conflict(20%) + Availability(20%)</code>
          </div>
        </div>
      </section>

      {/* ═══════════ VENUES ═══════════ */}
      <section className="section section-dark">
        <div className="section-inner">
          <h2 className="section-title light">
            <span className="section-tag">17 Campus Venues</span>
            9 venue types across the festival grounds
          </h2>
          <div className="venues-grid">
            {VENUES.map((v) => (
              <div key={v.name} className="venue-chip">
                <span className="venue-emoji">{v.emoji}</span>
                <div>
                  <div className="venue-name">{v.name}</div>
                  <div className="venue-tag">{v.tag}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ═══════════ LOCATION MAP ═══════════ */}
      <section className="section" id="location">
        <div className="section-inner">
          <h2 className="section-title">
            <span className="section-tag">Festival Grounds</span>
            Real-world location
          </h2>
          <div className="map-embed-container" style={{ borderRadius: '16px', overflow: 'hidden', boxShadow: '0 10px 30px rgba(0,0,0,0.3)', border: '1px solid rgba(255,255,255,0.1)' }}>
            <iframe
              width="100%"
              height="450"
              style={{ border: 0 }}
              loading="lazy"
              allowFullScreen
              src={`https://www.google.com/maps/embed/v1/place?key=${process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY}&q=Jawaharlal+Nehru+Stadium,+New+Delhi`}
            />
          </div>
        </div>
      </section>

      {/* ═══════════ CTA FOOTER ═══════════ */}
      <section className="section cta-section">
        <div className="section-inner" style={{ textAlign: "center" }}>
          <h2 className="cta-title">Ready to explore?</h2>
          <p className="cta-subtitle">
            The simulator is already running a compressed 3-day festival cycle. Watch Day 1 matches,
            Day 2 conflicts, and Day 3 finals pressure form and resolve in real time.
          </p>
          <div className="hero-cta" style={{ justifyContent: "center" }}>
            <Link href="/map" className="cta-primary">
              <span className="cta-icon">🗺️</span>
              Open Campus Map
              <span className="cta-arrow">→</span>
            </Link>
            <Link href="/chat" className="cta-secondary">
              <span className="cta-icon">💬</span>
              Try the Concierge
            </Link>
            <Link href="/hi" className="cta-ghost" lang="hi" hrefLang="hi">
              हिन्दी
            </Link>
          </div>
        </div>
      </section>

      {/* ═══════════ FOOTER ═══════════ */}
      <footer className="landing-footer">
        <span>FestiveX · Built with Google ADK · Gemini 3 Flash · Next.js</span>
      </footer>
    </main>
  );
}
