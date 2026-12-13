import { Component, ReactNode, useRef, useState } from "react";
import { Report } from "./lib/Report";
import { Recurring, Contests, Difficulty, Pressure } from "./lib/Analysis";
import { Overview, Mistakes } from "./lib/Profile";
import { analyse, AnalysisError, samples } from "./api/client";
import type { Dashboard } from "./api/types";
import { capitalise, num, rankColor } from "./lib/theme";

const tabs = {
  profile: "Overview",
  mistakes: "Mistakes",
  recurring: "Recurring patterns",
  contests: "Contests",
  difficulty: "Difficulty",
  timepressure: "Time pressure",
  report: "Report",
};
type Tab = keyof typeof tabs;
const order = Object.keys(tabs) as Tab[];

// Pre-warmed caches (see scripts/seed.py): one click, instant analysis.
const demoHandles = ["tourist", "Errichto", "SecondThread", "neal", "jiangly"];

class PanelBoundary extends Component<
  { children: ReactNode; fallback: ReactNode },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}

function panel(tab: Tab, d: Dashboard, go: (t: Tab) => void) {
  if (tab === "profile") return <Overview d={d} onOpen={go} />;
  if (tab === "mistakes") return <Mistakes m={d.mistakes.data} />;
  if (tab === "recurring") return <Recurring r={d.recurring.data} />;
  if (tab === "contests") return <Contests c={d.contests.data} />;
  if (tab === "difficulty") return <Difficulty d={d.difficulty.data} />;
  if (tab === "timepressure") return <Pressure d={d} />;
  if (tab === "report") return <Report report={d.report.data} />;
  return null;
}

function Logo() {
  return (
    <svg width="26" height="26" viewBox="0 0 26 26" fill="none" aria-hidden>
      <rect x="1" y="1" width="24" height="24" rx="6" fill="#f2c14e" />
      <path d="M5 17.5l4.5-5 3.5 3 3-4.5 5 6" stroke="#1d1405" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M5 21h16" stroke="#1d1405" strokeWidth="1.6" strokeLinecap="round" opacity=".55" />
    </svg>
  );
}

export default function App() {
  const [d, setData] = useState(samples);
  const [tab, select] = useState<Tab>("profile");
  const [loading, setLoading] = useState(false);
  const [analysed, setAnalysed] = useState(false);
  const [failure, setFailure] = useState<{ handle: string; title: string } | null>(null);
  const p = d.profile.data;
  const [handle, setHandle] = useState(p.handle);
  const tabRefs = useRef<Record<string, HTMLButtonElement | null>>({});

  function go(t: Tab) {
    select(t);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function run(h: string) {
    const name = h.trim();
    if (!name || loading) return;
    setHandle(name);
    setLoading(true);
    setFailure(null);
    try {
      setData(await analyse(name));
      setAnalysed(true);
    } catch (error) {
      setFailure({
        handle: name,
        title: error instanceof AnalysisError ? error.message : "Not ingested",
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <header className="shell">
        <div className="wrap">
          <div className="shell-top">
            <div className="brand">
              <Logo />
              <span>
                Forensics <small>Codeforces mistake analysis</small>
              </span>
            </div>
            <form
              className="search"
              role="search"
              onSubmit={(e) => {
                e.preventDefault();
                run(handle);
              }}
            >
              <div className="field">
                <label htmlFor="handle">Codeforces handle</label>
                <input
                  id="handle"
                  required
                  autoComplete="off"
                  spellCheck={false}
                  value={handle}
                  onChange={(e) => setHandle(e.target.value)}
                  placeholder="e.g. tourist"
                />
              </div>
              <button className="btn btn-primary" disabled={loading}>
                {loading ? "Analysing…" : "Analyse"}
              </button>
            </form>
            <div className="demo" aria-label="Example handles">
              <span>Examples:</span>
              {demoHandles.map((h) => (
                <button
                  key={h}
                  type="button"
                  aria-pressed={h === p.handle}
                  disabled={loading}
                  onClick={() => run(h)}
                >
                  {h}
                </button>
              ))}
            </div>
          </div>
          <div className="tabrow">
          <nav className="tabs" role="tablist" aria-label="Analysis panels">
            {order.map((t, i) => (
              <button
                key={t}
                ref={(el) => (tabRefs.current[t] = el)}
                role="tab"
                id={"tab-" + t}
                aria-controls="panel"
                aria-selected={tab === t}
                tabIndex={tab === t ? 0 : -1}
                onClick={() => go(t)}
                onKeyDown={(e) => {
                  const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
                  if (!step) return;
                  e.preventDefault();
                  const next = order[(i + step + order.length) % order.length];
                  go(next);
                  tabRefs.current[next]?.focus();
                }}
              >
                {tabs[t]}
              </button>
            ))}
          </nav>
            {!loading && !failure && (
              <div className="who">
                <dl>
                  <div>
                    <dt>Analysing</dt>
                    <dd>{p.handle}</dd>
                  </div>
                  <div>
                    <dt>Rating · peak</dt>
                    <dd className="mono">
                      {num(p.rating)} · {num(p.maxRating)}
                    </dd>
                  </div>
                  <div>
                    <dt>Rank</dt>
                    <dd style={{ color: rankColor(p.rank) }}>{p.rank ? capitalise(p.rank) : "Unrated"}</dd>
                  </div>
                </dl>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="wrap" id="panel" role="tabpanel" aria-labelledby={"tab-" + tab}>
        {loading ? (
          <div role="status" aria-live="polite">
            <div className="progress mb-5" />
            <p className="mb-6 how" style={{ fontSize: 15 }}>
              Reading the submission history for <b>{handle}</b>. A handle we have not seen before can take up
              to 90 seconds; cached handles load instantly.
            </p>
            <div className="skeleton h-12 mb-5" style={{ maxWidth: 520 }} />
            <div className="skeleton h-20 mb-5" />
            <div className="skeleton h-80" />
          </div>
        ) : failure ? (
          <section role="alert" className="card" style={{ maxWidth: 640 }}>
            <h1>{failure.title}</h1>
            <p className="how" style={{ fontSize: 15, marginTop: 8 }}>
              {failure.title === "Handle not found"
                ? `Codeforces has no user called “${failure.handle}”. Check the spelling, or try one of the example handles above.`
                : `We couldn’t load the submissions for “${failure.handle}”. The analysis server may be offline, or Codeforces may be rate-limiting. Try again in a minute.`}
            </p>
            <div className="flex gap-3 mt-5">
              <button className="btn btn-primary" onClick={() => run(failure.handle)}>
                Try again
              </button>
              <button className="btn btn-quiet" onClick={() => setFailure(null)}>
                Back to {p.handle}
              </button>
            </div>
          </section>
        ) : (
          <div key={tab + p.handle} className="panel-enter">
            {d[tab].stale && (
              <p className="sample mb-4" role="note">
                {analysed
                  ? `Sample data for ${d[tab].data.handle}: this panel didn’t load for ${handle}.`
                  : `Sample data for ${d[tab].data.handle}. Enter a Codeforces handle above to analyse a real history.`}
              </p>
            )}
            <PanelBoundary
              key={tab}
              fallback={
                <>
                  <p className="sample mb-4" role="note">
                    This panel received data it couldn’t read, so sample data for {samples[tab].data.handle} is
                    shown instead.
                  </p>
                  {panel(tab, samples, go)}
                </>
              }
            >
              {panel(tab, d, go)}
            </PanelBoundary>
          </div>
        )}
      </main>
    </>
  );
}
