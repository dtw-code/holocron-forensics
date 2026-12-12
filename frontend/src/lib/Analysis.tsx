import { Fragment, useState, ReactNode } from "react";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ReferenceArea,
  ReferenceLine,
  Cell,
} from "recharts";
import type { Dashboard, Responses } from "../api/types";
import { MISTAKE_LABELS } from "../api/fixtures";
import { axis, colors, pct, signed, tip } from "./theme";

function Rows<T>({
  headers,
  rows,
  cells,
  detail,
}: {
  headers: string[];
  rows: T[];
  cells: (x: T) => ReactNode[];
  detail: (x: T) => ReactNode;
}) {
  const [open, set] = useState(-1);
  return (
    <section className="overflow-auto">
      {!rows.length ? (
        "No data yet"
      ) : (
        <table>
          <thead>
            <tr>
              {headers.map((h) => (
                <th key={h}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((x, i) => (
              <Fragment key={i}>
                <tr
                  className="cursor-pointer hover:bg-slate-800"
                  onClick={() => set(open === i ? -1 : i)}
                >
                  {cells(x).map((c, j) => (
                    <td key={j}>
                      {j ? (
                        c
                      ) : (
                        <button aria-expanded={open === i}>
                          {open === i ? "−" : "+"}　{c}
                        </button>
                      )}
                    </td>
                  ))}
                </tr>
                {open === i && (
                  <tr>
                    <td colSpan={headers.length}>{detail(x)}</td>
                  </tr>
                )}
              </Fragment>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
export function Recurring({ r }: { r: Responses["recurring"] }) {
  return (
    <Rows
      headers={[
        "Pattern",
        "Topic",
        "Occurrences",
        "Wasted submissions",
        "Trend",
        "Score",
      ]}
      rows={[...r.clusters].sort((a, b) => b.score - a.score)}
      cells={(x) => [
        x.label,
        x.topic,
        x.occurrences,
        x.wastedSubmissions,
        <code
          className="bg-slate-800 rounded px-2 py-1"
          style={{
            color:
              x.trend === "improving"
                ? colors[0]
                : x.trend === "worsening"
                  ? colors[4]
                  : axis.stroke,
          }}
        >
          {x.trend === "improving"
            ? "↘"
            : x.trend === "worsening"
              ? "↗"
              : "→"}{" "}
          {x.trend}
        </code>,
        x.score.toFixed(1),
      ]}
      detail={(x) => (
        <code>Examples　{x.exampleProblemKeys.join("　·　")}</code>
      )}
    />
  );
}
export function Contests({ c }: { c: Responses["contests"] }) {
  return (
    <Rows
      headers={[
        "Contest",
        "Rating change",
        "Solved / attempted",
        "Wasted submissions",
      ]}
      rows={[...c.contests].sort((a, b) => b.startedAt - a.startedAt)}
      cells={(x) => [
        x.contestName,
        <code style={{ color: x.ratingDelta < 0 ? colors[4] : colors[0] }}>
          {x.ratingDelta == null ? "—" : signed(x.ratingDelta)}
        </code>,
        x.problemsSolved + " / " + x.problemsAttempted,
        x.wastedSubmissions,
      ]}
      detail={(x) => {
        const minutes: Record<string, number | undefined> = x.minutesPerProblem;
        const order = [...new Set([...x.solveOrder, ...Object.keys(minutes)])];
        return (
          <>
            <div className="flex h-4 rounded overflow-hidden my-3">
              {order.map((k, i) => (
                <div
                  key={k}
                  title={k + " · " + minutes[k] + " min"}
                  style={{ flex: minutes[k] ?? 0, background: colors[i % 5] }}
                />
              ))}
            </div>
            {order.map((k, i) => (
              <code className="mr-5" key={k} style={{ color: colors[i % 5] }}>
                {k} {(minutes[k] ?? 0).toFixed(0)} min{" "}
                {x.outOfOrder &&
                i < x.solveOrder.length &&
                x.expectedOrder[i] !== k
                  ? "*"
                  : ""}
              </code>
            ))}
            {x.outOfOrder && <small>* Out of order</small>}
          </>
        );
      }}
    />
  );
}
const label = (key: string) =>
  MISTAKE_LABELS.get(key) ?? key.toLowerCase().replace(/_/g, " ");
const percentAxis = <YAxis {...axis} domain={[0, 1]} tickFormatter={pct} />;
export function Difficulty({ d }: { d: Responses["difficulty"] }) {
  const tags = [...new Set(d.bands.flatMap((b) => Object.keys(b.mistakeMix)))];
  return (
    <>
      <section className="overflow-auto">
        <h2>
          Accuracy by rating band　
          {d.cliffBand && <small>{d.cliffBand} · your cliff</small>}
        </h2>
        <div className="min-w-[550px]">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={d.bands}>
              <XAxis {...axis} dataKey="band" />
              {percentAxis}
              <Legend />
              <Tooltip
                contentStyle={tip}
                cursor={false}
                formatter={(v) => pct(Number(v))}
              />
              {d.cliffBand && (
                <ReferenceArea
                  x1={d.cliffBand}
                  x2={d.cliffBand}
                  fill={colors[2]}
                  fillOpacity={0.16}
                />
              )}
              <Bar dataKey="successRate" name="Success" fill={colors[0]} />
              <Bar
                dataKey="firstAttemptAccuracy"
                name="First-attempt accuracy"
                fill={colors[1]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>
      <section>
        <h2>Mistake mix</h2>
        {d.bands.map((b) => (
          <div key={b.band} className="flex items-center gap-4 my-3">
            <code className="w-24">{b.band}</code>
            <div className="flex flex-1 h-6 rounded overflow-hidden">
              {Object.entries(b.mistakeMix).map(([k, v]) => (
                <div
                  key={k}
                  title={label(k) + " · " + v}
                  style={{
                    flex: v,
                    background: colors[tags.indexOf(k) % 5],
                    opacity: 1 - 0.23 * Math.floor(tags.indexOf(k) / 5),
                  }}
                />
              ))}
            </div>
          </div>
        ))}
        <div className="flex flex-wrap gap-3 mt-6 text-xs">
          {tags.map((t, i) => (
            <span key={t}>
              <span
                style={{
                  color: colors[i % 5],
                  opacity: 1 - 0.23 * Math.floor(i / 5),
                }}
              >
                ■{" "}
              </span>
              {label(t)}
            </span>
          ))}
        </div>
      </section>
    </>
  );
}
function Accuracy({
  rows,
}: {
  rows: { label: string; firstAttemptAccuracy: number }[];
}) {
  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={rows} margin={{ right: 35, top: 10 }}>
        <XAxis {...axis} dataKey="label" padding={{ left: 26, right: 12 }} />
        {percentAxis}
        <Tooltip contentStyle={tip} formatter={(v) => pct(Number(v))} />
        <Line
          name="First-attempt accuracy"
          stroke={colors[0]}
          strokeWidth={3}
          dataKey="firstAttemptAccuracy"
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
export function Pressure({ d }: { d: Dashboard }) {
  const t = d.timepressure.data,
    l = d.longitudinal.data;
  return (
    <>
      <section>
        <div className="flex flex-wrap justify-between gap-3 items-center mb-6">
          <h2 className="max-w-xl">{t.verdict}</h2>
          <div>
            <p>Rush penalty</p>
            <code className="text-3xl" style={{ color: colors[2] }}>
              {signed(t.rushPenalty * 100)} pp
            </code>
          </div>
        </div>
        <p>First-attempt accuracy by contest minute</p>
        <Accuracy rows={t.buckets} />
      </section>
      <section>
        <h2>
          Monthly first-attempt accuracy　
          {d.longitudinal.stale && <small>sample data · {l.handle}</small>}
        </h2>
        <Accuracy rows={l.windows} />
        <p>Rating change (points)</p>
        <ResponsiveContainer width="100%" height={165}>
          <BarChart data={l.windows} margin={{ right: 35 }}>
            <XAxis {...axis} dataKey="label" />
            <YAxis {...axis} />
            <Tooltip contentStyle={tip} cursor={false} />
            <ReferenceLine y={0} stroke={axis.stroke} />
            <Bar dataKey="ratingDelta" name="Rating change">
              {l.windows.map((w) => (
                <Cell
                  key={w.label}
                  fill={w.ratingDelta < 0 ? colors[4] : colors[0]}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
        <div className="grid sm:grid-cols-2 gap-5 mt-5">
          {(["improving", "persistent"] as const).map((k) => (
            <div key={k}>
              <h2 className="capitalize">{k}</h2>
              {l[k].map((t) => (
                <p key={t}>{label(t)}</p>
              ))}
            </div>
          ))}
        </div>
      </section>
    </>
  );
}
