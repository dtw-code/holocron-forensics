import { Fragment, useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  ReferenceArea,
} from "recharts";
import {
  CAUSE_HELP,
  RANK_ZONES,
  axisTick,
  causeColor,
  fullDate,
  ink,
  monthYear,
  num,
  pct,
  radar,
  radarText,
  rowTint,
  signed,
  sun,
  tip,
  tipLabel,
} from "./theme";
import { MISTAKE_LABELS } from "../api/fixtures";
import type { Dashboard, Responses } from "../api/types";
import { BarStrip, Card, CellStrip, Empty, LineStrip, Meteogram, Outlook, PanelHead, RadarKey, Strip, Swatch, Tone, Verdicts } from "./ui";

export { Verdicts } from "./ui";

const accuracyTone = (v: number): Tone => (v >= 0.6 ? "calm" : v >= 0.4 ? "watch" : "severe");

export function Overview({ d, onOpen }: { d: Dashboard; onOpen: (t: "report" | "mistakes") => void }) {
  const p = d.profile.data;
  const findings = d.report.data.findings.slice(0, 3);
  const acc = p.firstAttemptAccuracy ?? 0;
  const history = p.ratingHistory.map((r) => ({ ...r, delta: r.newRating - r.oldRating }));
  const byId = new Map(d.contests.data.contests.map((c) => [c.contestId, c]));
  const recent = history.slice(-12);
  const cols = recent.map((r) => String(r.contestId));
  const rMin = recent.length ? Math.floor((Math.min(...recent.map((r) => r.newRating)) - 50) / 100) * 100 : 0;
  const rMax = recent.length ? Math.ceil((Math.max(...recent.map((r) => r.newRating)) + 50) / 100) * 100 : 1;

  const ratings = history.map((r) => r.newRating);
  const span = ratings.length ? Math.max(...ratings) - Math.min(...ratings) : 0;
  const step = span > 1600 ? 400 : 200;
  const lo = ratings.length ? Math.floor((Math.min(...ratings) - 50) / step) * step : 0;
  const hi = ratings.length ? Math.ceil((Math.max(...ratings) + 50) / step) * step : 0;
  const zones = RANK_ZONES.filter((z) => z.hi >= lo && z.lo <= hi);
  const yTicks = Array.from({ length: Math.round((hi - lo) / step) + 1 }, (_, i) => lo + i * step);
  const t0 = history[0]?.ratingUpdateTimeSeconds ?? 0;
  const t1 = history[history.length - 1]?.ratingUpdateTimeSeconds ?? 0;
  const xTicks = history.length > 1 ? Array.from({ length: 6 }, (_, i) => Math.round(t0 + ((t1 - t0) * i) / 5)) : undefined;

  return (
    <>
      <PanelHead
        title="Your history at a glance"
        how="Your latest rated contests lined up on one axis, then your full rating history. Every figure says exactly what it counts."
      />
      <Outlook figure={pct(acc)} unit="first-try" tone={accuracyTone(acc)}>
        About <b>{Math.round(acc * 10)} in 10</b> problems are accepted on your first submission. You solved{" "}
        <b>
          {num(p.problemsSolved)} of {num(p.problemsAttempted)}
        </b>{" "}
        problems you tried, sending <b>{num(p.wastedSubmissions)} rejected submissions</b> along the way.
      </Outlook>

      <div className="split">
        <Card
          title={recent.length ? `Your latest ${recent.length} rated contests, oldest to newest` : "Latest contests"}
          how="Columns are contests, labelled by Codeforces contest ID. Read down a column to see one contest; hover for its name."
        >
          {!recent.length ? (
            <Empty title="No rated contests yet">
              This handle hasn’t taken part in a rated contest, so there is no rating to chart. The other tabs still
              analyse practice submissions.
            </Empty>
          ) : (
            <Meteogram columns={cols} axisTitle="Contest ID" ariaLabel="Latest rated contests strip chart">
              <Strip title="Rating after contest" sub="Codeforces rating" tall>
                <LineStrip
                  labels={recent.map((r) => r.contestName)}
                  min={rMin}
                  max={rMax}
                  format={(v) => String(Math.round(v))}
                  series={[{ name: "Rating", color: sun, values: recent.map((r) => r.newRating) }]}
                  height={150}
                />
              </Strip>
              <Strip title="Rating change" sub="points gained or lost">
                <BarStrip
                  values={recent.map((r) => r.delta)}
                  format={signed}
                  colors={[radar[0], radar[4]]}
                  labels={recent.map((r) => r.contestName)}
                  height={110}
                />
              </Strip>
              <Strip title="Solved / tried" sub="problems in the contest">
                <CellStrip
                  plain
                  values={recent.map((r) => byId.get(r.contestId)?.problemsSolved ?? null)}
                  text={(v, i) => `${v}/${byId.get(recent[i].contestId)?.problemsAttempted ?? "?"}`}
                />
              </Strip>
              <Strip title="Wasted submissions" sub="rejected tries">
                <CellStrip
                  values={recent.map((r) => byId.get(r.contestId)?.wastedSubmissions ?? null)}
                  color={(v) => radar[wastedStep(v)]}
                  text={(v) => <span style={{ color: radarText[wastedStep(v)] }}>{v}</span>}
                  title={(v, i) => `${recent[i].contestName}: ${v} rejected submissions`}
                />
              </Strip>
            </Meteogram>
          )}
        </Card>

        <aside>
          <section className="side">
            <RadarKey title="Wasted submissions colour" low="few rejected tries" high="many" steps={["0–1", "2–3", "4–5", "6–7", "8+"]} />
          </section>
          <section className="side">
            <h2>Biggest findings</h2>
            <p>The three habits costing you the most, from the Report.</p>
            {findings.length ? (
              <ol className="mt-3 flex flex-col gap-3">
                {findings.map((f, i) => (
                  <li key={f.id} className="flex gap-3" style={{ fontSize: 14 }}>
                    <span className="mono" style={{ color: ink.faint }}>
                      {i + 1}
                    </span>
                    <span>{f.title}</span>
                  </li>
                ))}
              </ol>
            ) : (
              <p className="mt-2">No findings yet: not enough failed attempts to call a pattern.</p>
            )}
            <button className="btn btn-quiet mt-4" onClick={() => onOpen("report")}>
              Open the report
            </button>
          </section>
          <section className="side">
            <h2>How to read the colours</h2>
            <p>The band at the top of each tab gives the answer first. Its colour, and every ramp, uses one scale:</p>
            <div className="mt-3">
              <RadarKey title="Trouble scale" low="healthy" high="costing you now" />
            </div>
            <div className="legend mt-3">
              <Swatch color={sun}>Gold: a headline figure or the main series, no judgement</Swatch>
            </div>
          </section>
        </aside>
      </div>

      {history.length > 0 && (
        <Card
          title="Full rating history"
          how="Each point is one rated contest. Shaded bands are Codeforces rank zones, so you can see which title each result held."
          right={<span className="mono how">{history.length} contests</span>}
          className="mt-5"
        >
          <ResponsiveContainer width="100%" height={320}>
            <LineChart data={history} margin={{ top: 10, right: 16, bottom: 26, left: 8 }}>
              {zones.map((z) => (
                <ReferenceArea
                  key={z.name}
                  y1={Math.max(z.lo, lo)}
                  y2={Math.min(z.hi + 1, hi)}
                  fill={z.color}
                  fillOpacity={0.09}
                  stroke="none"
                  ifOverflow="hidden"
                  label={
                    (Math.min(z.hi + 1, hi) - Math.max(z.lo, lo)) / (hi - lo || 1) < 0.07
                      ? undefined
                      : { value: z.name, position: "insideTopLeft", fill: z.color, fontSize: 11.5 }
                  }
                />
              ))}
              <CartesianGrid vertical={false} stroke={ink.line} strokeDasharray="3 6" />
              <XAxis
                dataKey="ratingUpdateTimeSeconds"
                type="number"
                scale="time"
                domain={[t0, t1]}
                ticks={xTicks}
                tickFormatter={monthYear}
                tick={axisTick}
                tickLine={false}
                axisLine={{ stroke: ink.lineStrong }}
                tickMargin={8}
                label={{ value: "Contest date", position: "bottom", offset: 10, fill: ink.dim, fontSize: 12.5 }}
              />
              <YAxis
                domain={[lo, hi]}
                ticks={yTicks}
                allowDecimals={false}
                tick={axisTick}
                tickLine={false}
                axisLine={false}
                width={56}
                label={{ value: "Rating", angle: -90, position: "insideLeft", fill: ink.dim, fontSize: 12.5, dx: -2 }}
              />
              <Tooltip
                contentStyle={tip}
                labelStyle={tipLabel}
                labelFormatter={(_, payload) => {
                  const r = payload?.[0]?.payload;
                  return r ? `${r.contestName} · ${fullDate(r.ratingUpdateTimeSeconds)}` : "";
                }}
                formatter={(v, _n, item) => [`${v} (${signed(item.payload.delta)})`, "Rating after contest"]}
              />
              <Line
                dataKey="newRating"
                name="Rating"
                stroke={sun}
                strokeWidth={2.5}
                dot={history.length <= 40 ? { r: 3.5, fill: ink.surface, stroke: sun, strokeWidth: 2 } : false}
                activeDot={{ r: 5 }}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
          <p className="how">
            Started at <b className="mono">{num(history[0].oldRating)}</b>, now{" "}
            <b className="mono">{num(history[history.length - 1].newRating)}</b>, peak{" "}
            <b className="mono">{num(p.maxRating)}</b>.
          </p>
        </Card>
      )}
    </>
  );
}

const wastedStep = (w: number) => Math.min(4, Math.floor(Math.max(0, w) / 2));

const causeLabel = (tag: string, fallback?: string) => MISTAKE_LABELS.get(tag) ?? fallback ?? tag;

export function Mistakes({ m }: { m: Responses["mistakes"] }) {
  const rows = [...m.mistakes]
    .filter((x) => x.count > 0)
    .sort((a, b) => b.count - a.count)
    .map((x) => ({ ...x, label: causeLabel(x.tag, x.label) }));
  const [open, setOpen] = useState("");
  const top = rows[0];
  const peak = Math.max(1, ...rows.map((r) => r.count));
  const total = rows.reduce((s, r) => s + r.count, 0) || 1;
  const second = rows[1];

  return (
    <>
      <PanelHead
        title="What goes wrong when a submission fails"
        how="Every problem you got wrong at least once is one attempt chain. Each chain is tagged with the causes below; the line under each name is the exact rule used to detect it."
      />
      {top ? (
        <Outlook figure={pct(top.count / total)} unit="of mistakes" tone={top.count / total >= 0.25 ? "severe" : "watch"}>
          <b>{top.label}</b> is your most common cause: {top.count} of {total} tagged mistakes
          {second && second.count > 0 && top.count >= second.count * 1.5
            ? `, ${(top.count / second.count).toFixed(1)}× the next cause (${second.label.toLowerCase()})`
            : ""}
          . Select any cause to see the submissions behind it.
        </Outlook>
      ) : null}

      <div className="split">
        <Card
          title="Mistakes by cause"
          how="Bar length is the number of attempt chains with that cause. Select a row to open example submissions."
        >
          {!rows.length ? (
            <Empty title="No mistakes recorded">Every problem on this handle was accepted first time, so there is nothing to classify.</Empty>
          ) : (
            <div className="barlist">
              <div className="barlist-scale" aria-hidden>
                <span>Cause and how it’s detected</span>
                <span>Attempt chains with this cause</span>
                <span style={{ textAlign: "right" }}>Chains · share</span>
              </div>
              {rows.map((x) => {
                const isOpen = open === x.tag;
                return (
                  <Fragment key={x.tag}>
                    <button
                      type="button"
                      className="barlist-row"
                      aria-expanded={isOpen}
                      aria-controls={"ev-" + x.tag}
                      data-mistake={x.tag}
                      onClick={() => setOpen(isOpen ? "" : x.tag)}
                    >
                      <span className="barlist-name">
                        <b>
                          <i className="swatch" aria-hidden>
                            <i style={{ background: causeColor(x.tag) }} />
                          </i>
                          {x.label}
                        </b>
                        <span>{CAUSE_HELP[x.tag] ?? "Detected from the verdict sequence."}</span>
                      </span>
                      <span className="barlist-track" aria-hidden>
                        <i style={{ width: (x.count / peak) * 100 + "%", background: causeColor(x.tag) }} />
                      </span>
                      <span className="barlist-val">
                        <b>{x.count}</b>
                        <span>{pct(x.count / total)}</span>
                      </span>
                    </button>
                    {isOpen && (
                      <div id={"ev-" + x.tag} className="py-3 pl-1 table-wrap" style={{ background: rowTint }}>
                        <p className="how mb-2" style={{ marginTop: 0 }}>
                          {x.affectedProblems} problems affected. Examples, newest first; each problem links to the
                          rejected submission on Codeforces.
                        </p>
                        {x.examples.length ? (
                          <table>
                            <thead>
                              <tr>
                                <th>Problem</th>
                                <th className="num">
                                  Rating<small>difficulty</small>
                                </th>
                                <th>
                                  Verdicts, in order<small>AC accepted · WA wrong · TLE too slow</small>
                                </th>
                                <th className="num">Tries</th>
                              </tr>
                            </thead>
                            <tbody>
                              {x.examples.map((e, i) => (
                                <tr key={(e.url ?? "") + i}>
                                  <td>
                                    {e.url ? (
                                      <a href={e.url} target="_blank" rel="noreferrer" className="mono">
                                        {e.problemKey}
                                      </a>
                                    ) : (
                                      <span className="mono">{e.problemKey}</span>
                                    )}{" "}
                                    <span style={{ color: ink.dim }}>{e.problemName}</span>
                                  </td>
                                  <td className="num">{e.problemRating ?? "unrated"}</td>
                                  <td>
                                    <Verdicts items={e.verdictSequence} />
                                  </td>
                                  <td className="num">{e.attemptCount}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        ) : (
                          <Empty title="No example submissions stored for this cause" />
                        )}
                      </div>
                    )}
                  </Fragment>
                );
              })}
            </div>
          )}
        </Card>
        <aside>
          <section className="side">
            <h2>What was counted</h2>
            <dl className="mt-2 flex flex-col gap-2" style={{ fontSize: 14 }}>
              <div className="flex justify-between">
                <dt>Attempt chains</dt>
                <dd className="mono">{num(m.totalChains)}</dd>
              </div>
              <div className="flex justify-between">
                <dt>Tagged mistakes</dt>
                <dd className="mono">{num(m.totalMistakes)}</dd>
              </div>
            </dl>
            <p className="mt-3">
              One chain can carry several causes (a misread that then times out counts twice), so mistakes add up to
              more than chains.
            </p>
          </section>
        </aside>
      </div>
    </>
  );
}
