import { useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  BarChart,
  Bar,
  Cell,
  LabelList,
} from "recharts";
import { colors, axis, tip, pct, ramp } from "./theme";
import { MISTAKE_LABELS } from "../api/fixtures";
import type { Responses } from "../api/types";
export function Overview({ p }: { p: Responses["profile"] }) {
  const stats = [
    ["Problems attempted", p.problemsAttempted],
    ["Problems solved", p.problemsSolved],
    ["First-attempt accuracy", pct(p.firstAttemptAccuracy)],
    ["Wasted submissions", p.wastedSubmissions],
  ];
  return (
    <>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-x-4">
        {stats.map(([label, value], i) => (
          <section key={label}>
            <p>{label}</p>
            <div
              className="font-mono text-4xl mt-3"
              style={{ color: i === 1 ? colors[0] : undefined }}
            >
              {value}
            </div>
          </section>
        ))}
      </div>
      <section>
        <h2>
          Rating history{" "}
          <code className="float-right text-sm">
            {p.ratingHistory.length} contests
          </code>
        </h2>
        {!p.ratingHistory.length ? (
          "No rated contests yet"
        ) : (
          <ResponsiveContainer width="100%" height={320}>
            <LineChart
              data={p.ratingHistory}
              margin={{ right: 22, top: 15, bottom: 22 }}
            >
              <CartesianGrid
                vertical={false}
                stroke="#2a394c"
                strokeDasharray="4 5"
              />
              <XAxis
                {...axis}
                dataKey="contestId"
                tickMargin={10}
                label={{
                  value: "Contest ID",
                  position: "bottom",
                  fill: axis.stroke,
                }}
              />
              <YAxis
                {...axis}
                domain={["auto", "auto"]}
                allowDecimals={false}
              />
              <Tooltip
                contentStyle={tip}
                labelFormatter={(id) => "Contest " + id}
              />
              <Line
                dataKey="newRating"
                name="Rating"
                stroke={colors[0]}
                strokeWidth={3}
                dot={{ r: 4, fill: tip.background, strokeWidth: 2 }}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </section>
    </>
  );
}
export function Verdicts({ items }: { items: string[] }) {
  const codes: Record<string, [string, string]> = {
    OK: ["OK", colors[0]],
    WRONG_ANSWER: ["WA", colors[4]],
    TIME_LIMIT_EXCEEDED: ["TLE", colors[2]],
    RUNTIME_ERROR: ["RE", colors[3]],
    MEMORY_LIMIT_EXCEEDED: ["MLE", axis.stroke],
  };
  return (
    <span className="inline-flex gap-1 flex-wrap">
      {items.map((v, i) => (
        <code
          key={i}
          title={v}
          style={{ color: codes[v]?.[1] ?? axis.stroke }}
          className="bg-slate-800 px-2 rounded text-xs py-1"
        >
          {codes[v]?.[0] ?? v}
        </code>
      ))}
    </span>
  );
}
export function Mistakes({ m }: { m: Responses["mistakes"] }) {
  const rows = [...m.mistakes]
    .sort((a, b) => b.count - a.count)
    .map((x) => ({ ...x, label: MISTAKE_LABELS.get(x.tag) ?? x.label }));
  const [tag, set] = useState("");
  const selected = rows.find((x) => x.tag === tag);
  // Use the rendered bar's tag, independent of scroll and tooltip coordinates.
  function toggleBar(target: EventTarget) {
    if (!(target instanceof Element)) return;
    const hit = target.closest("[data-mistake]")?.getAttribute("data-mistake");
    if (hit) set((current) => (current === hit ? "" : hit));
  }
  return (
    <>
      <section className="overflow-auto">
        <h2>Mistakes by count</h2>
        <p>Select a bar to inspect submissions below.</p>
        {rows.length ? (
          <div
            style={{ minWidth: 530 }}
            onClickCapture={(event) => toggleBar(event.target)}
            onKeyDownCapture={(event) => {
              if (event.key !== "Enter" && event.key !== " ") return;
              event.preventDefault();
              if (!event.repeat) toggleBar(event.target);
            }}
          >
            <ResponsiveContainer width="100%" height={rows.length * 36 + 40}>
              <BarChart layout="vertical" data={rows} margin={{ right: 38 }}>
                <XAxis type="number" {...axis} allowDecimals={false} />
                <YAxis
                  {...axis}
                  type="category"
                  dataKey="label"
                  width={245}
                  interval={0}
                />
                <Bar
                  dataKey="count"
                  barSize={17}
                  radius={[0, 4, 4, 0]}
                  cursor="pointer"
                  isAnimationActive={false}
                >
                  {rows.map((x, i) => (
                    <Cell
                      key={x.tag}
                      data-mistake={x.tag}
                      role="button"
                      tabIndex={0}
                      aria-label={x.label}
                      aria-expanded={x.tag === tag}
                      fill={
                        x.tag === tag
                          ? colors[1]
                          : ramp[Math.max(0, 4 - Math.floor(i / 3))]
                      }
                    />
                  ))}
                  <LabelList dataKey="count" position="right" fill="white" />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          "No mistakes recorded."
        )}
      </section>
      {selected && (
        <section className="overflow-auto">
          <h2>{selected.label}</h2>
          <table>
            <thead>
              <tr>
                <th>Problem</th>
                <th>Rating</th>
                <th>Verdicts</th>
                <th>Attempts</th>
              </tr>
            </thead>
            <tbody>
              {selected.examples.map((x) => (
                <tr key={x.url}>
                  <td>
                    <a href={x.url} target="_blank" rel="noreferrer">
                      {x.problemKey} ↗
                    </a>{" "}
                    {x.problemName}
                  </td>
                  <td>{x.problemRating ?? "—"}</td>
                  <td>
                    <Verdicts items={x.verdictSequence} />
                  </td>
                  <td>{x.attemptCount}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  );
}
