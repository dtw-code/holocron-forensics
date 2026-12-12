import { Report } from "./lib/Report";
import { Recurring, Contests, Difficulty, Pressure } from "./lib/Analysis";
import { Overview, Mistakes } from "./lib/Profile";
import { Component, ReactNode, useState } from "react";
import { analyse, AnalysisError, samples } from "./api/client";
import type { Dashboard } from "./api/types";
const tabs = {
  profile: "Overview",
  mistakes: "Mistakes",
  recurring: "Recurring",
  contests: "Contests",
  difficulty: "Difficulty",
  timepressure: "Time pressure",
  report: "Report",
};
type Tab = keyof typeof tabs;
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
function panel(tab: Tab, d: Dashboard) {
  if (tab === "profile") return <Overview p={d.profile.data} />;
  if (tab === "mistakes") return <Mistakes m={d.mistakes.data} />;
  if (tab === "recurring") return <Recurring r={d.recurring.data} />;
  if (tab === "contests") return <Contests c={d.contests.data} />;
  if (tab === "difficulty") return <Difficulty d={d.difficulty.data} />;
  if (tab === "timepressure") return <Pressure d={d} />;
  if (tab === "report") return <Report report={d.report.data} />;
  return null;
}
export default function App() {
  const [d, setData] = useState(samples);
  const [tab, select] = useState<Tab>("profile");
  const [loading, setLoading] = useState(false);
  const [failure, setFailure] = useState<{
    handle: string;
    title: string;
  } | null>(null);
  const p = d.profile.data;
  const [handle, setHandle] = useState(p.handle);
  return (
    <>
      <header>
        <div className="wrap flex flex-wrap items-center justify-between gap-5">
          <strong className="flex items-center gap-3 text-xl tracking-tight">
            <svg
              width="32"
              height="32"
              viewBox="0 0 32 32"
              fill="none"
              stroke="var(--mint)"
              strokeWidth="2.4"
            >
              <path d="M3 11V4h8M21 4h8v7M29 21v7h-8M11 28H3v-7M9 21v-7m7 7V9m7 12V12" />
            </svg>
            Forensics
          </strong>
          <form
            className="flex gap-2"
            onSubmit={async (e) => {
              e.preventDefault();
              if (!handle.trim() || loading) return;
              setLoading(true);
              setFailure(null);
              try {
                setData(await analyse(handle.trim()));
              } catch (error) {
                setFailure({
                  handle: handle.trim(),
                  title:
                    error instanceof AnalysisError
                      ? error.message
                      : "Not ingested",
                });
              } finally {
                setLoading(false);
              }
            }}
          >
            <input
              required
              aria-label="Codeforces handle"
              value={handle}
              onChange={(e) => setHandle(e.target.value)}
              placeholder="Codeforces handle"
            />
            <button className="primary" disabled={loading}>
              Analyse →
            </button>
          </form>
          {!loading && !failure && (
            <div className="flex items-center gap-3">
              <b>{p.handle}</b>
              <code>
                {p.rating ?? "—"} · max {p.maxRating ?? "—"}
              </code>
              {d.profile.stale && <small>sample data</small>}
            </div>
          )}
        </div>
      </header>
      <main className="wrap">
        <nav>
          {(Object.keys(tabs) as Tab[]).map((t) => (
            <button key={t} aria-pressed={tab === t} onClick={() => select(t)}>
              {tabs[t]}
            </button>
          ))}
        </nav>
        {loading ? (
          <div role="status" className="animate-pulse">
            <p className="mb-4">
              Analysing submissions… First-time handles can take up to 90
              seconds to import.
            </p>
            <section className="h-32" />
            <section className="h-80" />
          </div>
        ) : failure ? (
          <section role="alert">
            <h1>{failure.title}</h1>
            <p className="break-words">
              {failure.title === "Handle not found"
                ? `Check the spelling of “${failure.handle}” and try again.`
                : `Couldn’t load submissions for “${failure.handle}”. Please try again.`}
            </p>
          </section>
        ) : (
          <>
            <div className="flex items-center flex-wrap gap-4 mb-6">
              <h1>{tabs[tab]}</h1>
              {d[tab].stale && (
                <small>sample data · {d[tab].data.handle}</small>
              )}
            </div>
            <PanelBoundary
              key={tab}
              fallback={
                <>
                  <small>
                    Invalid response · sample data · {samples[tab].data.handle}
                  </small>
                  {panel(tab, samples)}
                </>
              }
            >
              {panel(tab, d)}
            </PanelBoundary>
          </>
        )}
      </main>
    </>
  );
}
