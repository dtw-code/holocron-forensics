import type { Responses } from "../api/types";
import { Verdicts } from "./Profile";
import { colors } from "./theme";

export function Report({ report }: { report: Responses["report"] }) {
  return (
    <article>
      <div className="flex flex-wrap justify-between gap-4 items-center mb-5">
        <code>Codeforces / {report.handle}</code>
        <button className="primary" onClick={() => window.print()}>
          Print report
        </button>
      </div>
      <h2 className="text-3xl sm:text-4xl max-w-4xl tracking-tight mb-8">
        {report.headline}
      </h2>
      {report.findings.map((f) => (
        <section key={f.id}>
          <div className="flex items-center justify-between mb-4">
            <small
              className="uppercase tracking-widest"
              style={{
                color:
                  f.severity === "high"
                    ? colors[4]
                    : f.severity === "medium"
                      ? colors[2]
                      : colors[0],
                background: "#223144",
              }}
            >
              {f.severity} severity
            </small>
            <div className="flex items-center gap-3 text-xs">
              Confidence{" "}
              <meter aria-label="Confidence" value={f.confidence} max={1} />
            </div>
          </div>
          <h2>{f.title}</h2>
          <blockquote className="border-l-2 border-slate-500 pl-4 text-slate-300 my-5">
            “{f.statistic}”
          </blockquote>
          <p className="uppercase tracking-widest text-xs">
            Submission evidence
          </p>
          {f.evidence.map((e) => (
            <a
              key={e.url}
              className="flex flex-wrap justify-between gap-2 py-3 border-b border-slate-700"
              href={e.url}
              rel="noreferrer"
              target="_blank"
            >
              <span>
                {e.problemKey} · {e.problemName} ↗
              </span>
              <Verdicts items={e.verdictSequence} />
            </a>
          ))}
          <div className="action mt-6 rounded-lg p-4">
            <b className="block mb-1">Practice objective</b>
            {f.objective}
          </div>
        </section>
      ))}
    </article>
  );
}
