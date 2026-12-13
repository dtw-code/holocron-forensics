import type { Responses } from "../api/types";
import { fullDate, ink, pct, stateText, sun } from "./theme";
import { Card, Empty, PanelHead, Verdicts } from "./ui";

const severity: Record<string, [string, string]> = {
  high: ["High cost", stateText.bad],
  medium: ["Medium cost", stateText.watch],
  low: ["Low cost", stateText.good],
};

export function Report({ report }: { report: Responses["report"] }) {
  return (
    <article>
      <PanelHead
        title="Your improvement report"
        how="The patterns costing you the most, ranked. Each finding shows the numbers behind it, the submissions it comes from, and one practice objective. Confidence rises with the number of attempt chains behind the finding."
        aside={
          <button className="btn btn-primary no-print" onClick={() => window.print()}>
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden>
              <path d="M4 6V2h8v4M4 12H2V7h12v5h-2M4 10h8v4H4z" strokeLinejoin="round" />
            </svg>
            Print report
          </button>
        }
      />
      <section className="outlook" style={{ ["--tone" as string]: sun }}>
        <p style={{ fontSize: 19, fontWeight: 700, lineHeight: 1.4 }}>{report.headline}</p>
        <span className="how" style={{ marginTop: 0 }}>
          Codeforces handle <b className="mono" style={{ color: ink.text }}>{report.handle}</b> ·{" "}
          {fullDate(report.generatedAt)}
        </span>
      </section>

      {!report.findings.length ? (
        <Empty title="No findings yet">
          There aren’t enough failed attempts on this handle to call a pattern with confidence.
        </Empty>
      ) : (
        report.findings.map((f, i) => {
          const [sevLabel, sevColor] = severity[f.severity] ?? [f.severity, ink.dim];
          return (
            <Card key={f.id} title="" className="finding-card">
              <div className="finding">
                <span className="finding-rank mono" aria-label={`Finding ${i + 1}`}>
                  {i + 1}
                </span>
                <div>
                  <div className="flex flex-wrap items-center gap-x-5 gap-y-2" style={{ fontSize: 13 }}>
                    <span className="pill" style={{ color: sevColor }}>
                      {sevLabel}
                    </span>
                    <span className="inline-flex items-center gap-2" style={{ color: ink.dim }}>
                      Confidence
                      <span className="meter" aria-hidden>
                        <i style={{ width: pct(f.confidence) }} />
                      </span>
                      <b className="mono" style={{ color: ink.text }}>
                        {pct(f.confidence)}
                      </b>
                    </span>
                  </div>
                  <h2>{f.title}</h2>
                  <p className="stat">{f.statistic}</p>
                  {f.evidence.length > 0 && (
                    <div className="evidence">
                      <p className="how" style={{ margin: "10px 0 2px", fontWeight: 700, color: ink.text }}>
                        Evidence: the submissions this is based on
                      </p>
                      {f.evidence.map((e, j) => (
                        <a key={(e.url ?? "") + j} href={e.url ?? undefined} rel="noreferrer" target="_blank">
                          <span className="ev-name">
                            <span className="mono">{e.problemKey}</span>{" "}
                            <span style={{ color: ink.dim }}>{e.problemName}</span>
                          </span>
                          <Verdicts items={e.verdictSequence} />
                        </a>
                      ))}
                    </div>
                  )}
                  <div className="objective">
                    <b>Practice objective</b>
                    {f.objective}
                  </div>
                </div>
              </div>
            </Card>
          );
        })
      )}
    </article>
  );
}
