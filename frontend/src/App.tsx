/**
 * C0 placeholder. P3 owns frontend/** from Gate 1 and replaces this in C8.
 *
 * It exists to prove three things before P3 writes a line: the toolchain
 * builds, Tailwind is wired, and the contract fixtures import from outside the
 * Vite root. If this page renders its numbers, the scaffold is sound.
 */
import { useEffect, useState } from "react";
import report from "../../fixtures/report.json";
import difficulty from "../../fixtures/difficulty.json";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export default function App() {
  const [api, setApi] = useState<string>("checking…");

  useEffect(() => {
    fetch(`${API_BASE}/api/health`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((j) => setApi(j.ok ? "reachable" : "unexpected response"))
      .catch(() => setApi("unreachable — fixtures only"));
  }, []);

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <p className="font-mono text-xs uppercase tracking-widest text-slate-500">
        holocron / c0 scaffold
      </p>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight text-slate-100">
        Forensics
      </h1>
      <p className="mt-4 text-slate-400">
        Contract frozen. P3 replaces this page in C8.
      </p>

      <dl className="mt-10 grid grid-cols-2 gap-px overflow-hidden rounded border border-slate-800 bg-slate-800 sm:grid-cols-4">
        {[
          ["backend", api],
          ["findings", String(report.findings.length)],
          ["rating bands", String(difficulty.bands.length)],
          ["cliff band", difficulty.cliffBand ?? "none"],
        ].map(([k, v]) => (
          <div key={k} className="bg-slate-950 px-4 py-5">
            <dt className="text-xs uppercase tracking-wide text-slate-500">{k}</dt>
            <dd className="num mt-1 font-mono text-sm text-slate-200">{v}</dd>
          </div>
        ))}
      </dl>

      <p className="mt-10 border-l-2 border-slate-700 pl-4 text-sm leading-relaxed text-slate-400">
        {report.headline}
      </p>
    </main>
  );
}
