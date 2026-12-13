import { Fragment, ReactNode, useState } from "react";
import type { Dashboard, Responses } from "../api/types";
import { MISTAKE_LABELS } from "../api/fixtures";
import {
  CAUSE_HELP,
  bandLabel,
  causeColor,
  fullDate,
  ink,
  minutes,
  monthLabel,
  num,
  pct,
  problemUrl,
  radar,
  radarText,
  signed,
  sky,
  stateText,
  sun,
  topicLabel,
  trouble,
  troubleInk,
} from "./theme";
import {
  BarStrip,
  Card,
  CellStrip,
  Empty,
  LineStrip,
  Meteogram,
  Outlook,
  PanelHead,
  RadarKey,
  Strip,
  Swatch,
  Tone,
  TrendIcon,
} from "./ui";

const label = (key: string) => MISTAKE_LABELS.get(key) ?? key.toLowerCase().replace(/_/g, " ");

function Chevron() {
  return (
    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden>
      <path d="M4 2l4 4-4 4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

/** Expandable table rows, shown a page at a time. */
function Rows<T>({
  headers,
  rows,
  cells,
  detail,
  page = 20,
  noun,
}: {
  headers: ReactNode[];
  rows: T[];
  cells: (x: T) => ReactNode[];
  detail: (x: T) => ReactNode;
  page?: number;
  noun: string;
}) {
  const [open, setOpen] = useState(-1);
  const [shown, setShown] = useState(page);
  if (!rows.length) return <Empty title={`No ${noun} yet`} />;
  return (
    <>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              {headers.map((h, i) => (
                <th key={i} className={i > 0 ? "num" : undefined}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((x, i) => {
              const isOpen = open === i;
              return (
                <Fragment key={i}>
                  <tr className={"row" + (isOpen ? " row-open" : "")}>
                    {cells(x).map((c, j) => (
                      <td key={j} className={j ? "num" : undefined}>
                        {j ? (
                          c
                        ) : (
                          <button
                            type="button"
                            className="disclosure"
                            aria-expanded={isOpen}
                            onClick={() => setOpen(isOpen ? -1 : i)}
                          >
                            <Chevron />
                            {c}
                          </button>
                        )}
                      </td>
                    ))}
                  </tr>
                  {isOpen && (
                    <tr className="detail">
                      <td colSpan={headers.length}>{detail(x)}</td>
                    </tr>
                  )}
                </Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="flex items-center gap-4 mt-4 how">
        <span>
          Showing {Math.min(shown, rows.length)} of {rows.length} {noun}
        </span>
        {shown < rows.length && (
          <button type="button" className="btn btn-quiet" onClick={() => setShown(shown + page)}>
            Show {Math.min(page, rows.length - shown)} more
          </button>
        )}
      </div>
    </>
  );
}

const trendTone: Record<string, Tone> = { worsening: "severe", stable: "watch", improving: "calm" };
const trendColor: Record<string, string> = {
  worsening: stateText.bad,
  stable: stateText.watch,
  improving: stateText.good,
};
const trendWord: Record<string, string> = {
  worsening: "Getting worse",
  stable: "Steady",
  improving: "Improving",
};

export function Recurring({ r }: { r: Responses["recurring"] }) {
  const rows = [...r.clusters].sort((a, b) => b.score - a.score);
  const top = rows[0];
  const peak = Math.max(1, ...rows.map((x) => x.score));
  const count = (t: string) => rows.filter((x) => x.trend === t).length;
  return (
    <>
      <PanelHead
        title="Which mistakes keep coming back"
        how="A pattern is one cause on one problem topic, such as “misread the statement” on dp problems. Patterns are ranked by cost score; select one to see example problems."
      />
      {top ? (
        <Outlook figure={top.occurrences + "×"} unit="repeated" tone={trendTone[top.trend] ?? "watch"}>
          Your costliest pattern is <b>{top.label.toLowerCase()} on {topicLabel(top.topic)} problems</b>: seen{" "}
          {top.occurrences} times, costing {top.wastedSubmissions} rejected submissions. It is{" "}
          <b>{(trendWord[top.trend] ?? top.trend).toLowerCase()}</b> compared with your early history.
        </Outlook>
      ) : null}
      <div className="split">
        <Card
          title="Recurring patterns, costliest first"
          how="Times seen = attempt chains with this cause on this topic. Wasted = rejected submissions in those chains."
        >
          <Rows
            noun="patterns"
            headers={[
              "Pattern",
              <>Times seen<small>chains</small></>,
              <>Problems<small>distinct</small></>,
              <>Wasted<small>rejected tries</small></>,
              <>Trend<small>early vs recent</small></>,
              <>Cost score<small>higher = costlier</small></>,
            ]}
            rows={rows}
            cells={(x) => [
              <span key="p">
                <Swatch color={causeColor(x.tag)}>{x.label}</Swatch>
                <span style={{ color: ink.dim, fontWeight: 400 }}> on {topicLabel(x.topic)}</span>
              </span>,
              x.occurrences,
              x.affectedProblems,
              x.wastedSubmissions,
              <span
                className="inline-flex items-center gap-2 sans"
                style={{ color: trendColor[x.trend] ?? ink.dim }}
              >
                <TrendIcon trend={x.trend} />
                {trendWord[x.trend] ?? x.trend}
              </span>,
              <span className="inline-flex items-center gap-3">
                <span className="meter" aria-hidden>
                  <i style={{ width: (x.score / peak) * 100 + "%" }} />
                </span>
                {x.score.toFixed(0)}
              </span>,
            ]}
            detail={(x) => (
              <div className="flex flex-wrap gap-x-10 gap-y-2" style={{ fontSize: 14 }}>
                <span>
                  <span style={{ color: ink.dim }}>Example problems: </span>
                  {x.exampleProblemKeys.map((k, i) => {
                    const url = problemUrl(k);
                    return (
                      <Fragment key={k}>
                        {i > 0 && ", "}
                        {url ? (
                          <a className="mono" href={url} target="_blank" rel="noreferrer">
                            {k}
                          </a>
                        ) : (
                          <span className="mono">{k}</span>
                        )}
                      </Fragment>
                    );
                  })}
                </span>
                <span>
                  <span style={{ color: ink.dim }}>First seen </span>
                  {fullDate(x.firstSeen)}
                  <span style={{ color: ink.dim }}> · last seen </span>
                  {fullDate(x.lastSeen)}
                </span>
                <span style={{ color: ink.dim }}>{CAUSE_HELP[x.tag]}</span>
              </div>
            )}
          />
        </Card>
        <aside>
          <section className="side">
            <h2>Direction of travel</h2>
            <p>Compares how often each pattern appeared in the first third of your history with the last third.</p>
            <dl className="mt-3 flex flex-col gap-2" style={{ fontSize: 14 }}>
              {(["worsening", "stable", "improving"] as const).map((t) => (
                <div key={t} className="flex justify-between items-center">
                  <dt className="inline-flex items-center gap-2" style={{ color: trendColor[t] }}>
                    <TrendIcon trend={t} />
                    {trendWord[t]}
                  </dt>
                  <dd className="mono">{count(t)}</dd>
                </div>
              ))}
            </dl>
          </section>
          <section className="side">
            <h2>How the cost score works</h2>
            <p>
              Cause weight × (times seen + rejected tries). Causes that usually cost a problem outright, like a wrong
              approach, weigh more than slips like a compile error.
            </p>
          </section>
        </aside>
      </div>
    </>
  );
}

const wastedStep = (w: number) => Math.min(4, Math.floor(Math.max(0, w) / 2));
const WASTED_STEPS = ["0–1", "2–3", "4–5", "6–7", "8+"];

export function Contests({ c }: { c: Responses["contests"] }) {
  const all = [...c.contests].sort((a, b) => b.startedAt - a.startedAt);
  const recent = all.slice(0, 20).reverse();
  const rated = all.filter((x) => x.ratingDelta != null);
  const losses = rated.filter((x) => x.ratingDelta < 0).length;
  const messy = rated.filter((x) => x.wastedSubmissions >= 4);
  const clean = rated.filter((x) => x.wastedSubmissions < 4);
  const avg = (xs: typeof rated) => xs.reduce((s, x) => s + x.ratingDelta, 0) / (xs.length || 1);
  const lossShare = rated.length ? losses / rated.length : 0;
  const cols = recent.map((x) => String(x.contestId));

  return (
    <>
      <PanelHead
        title="How each contest went"
        how="The chart lines up your latest contests on one axis, so rating change, solves and wasted tries read together. The table below lists every contest; open a row for the time spent on each problem."
      />
      {rated.length ? (
        <Outlook
          figure={`${losses}/${rated.length}`}
          unit="contests lost rating"
          tone={lossShare > 0.5 ? "severe" : lossShare > 0.3 ? "watch" : "calm"}
        >
          You lost rating in{" "}
          <b>
            {losses} of {rated.length}
          </b>{" "}
          rated contests.
          {messy.length && clean.length ? (
            <>
              {" "}
              When you wasted 4 or more submissions your rating moved <b className="mono">{signed(avg(messy))}</b> on
              average, versus <b className="mono">{signed(avg(clean))}</b> in cleaner contests.
            </>
          ) : null}
        </Outlook>
      ) : null}

      {recent.length ? (
        <div className="split">
          <Card
            title={`Latest ${recent.length} contests, oldest to newest`}
            how="Columns are contests, labelled by Codeforces contest ID. Hover a cell for the contest name."
          >
            <Meteogram columns={cols} axisTitle="Contest ID" ariaLabel="Latest contests strip chart">
              <Strip title="Rating change" sub="points gained or lost">
                <BarStrip
                  values={recent.map((x) => x.ratingDelta ?? 0)}
                  format={signed}
                  colors={[radar[0], radar[4]]}
                  labels={recent.map((x) => x.contestName)}
                  height={130}
                />
              </Strip>
              <Strip title="Solved / tried" sub="problems in the contest">
                <CellStrip
                  plain
                  values={recent.map((x) => x.problemsSolved)}
                  text={(v, i) => `${v}/${recent[i].problemsAttempted}`}
                  title={(v, i) => `${recent[i].contestName}: solved ${v} of ${recent[i].problemsAttempted}`}
                />
              </Strip>
              <Strip title="Wasted submissions" sub="rejected tries">
                <CellStrip
                  values={recent.map((x) => x.wastedSubmissions)}
                  color={(v) => radar[wastedStep(v)]}
                  text={(v) => <span style={{ color: radarText[wastedStep(v)] }}>{v}</span>}
                  title={(v, i) => `${recent[i].contestName}: ${v} rejected submissions`}
                />
              </Strip>
              <Strip title="Abandoned" sub="failed, never solved">
                <CellStrip
                  plain
                  values={recent.map((x) => x.abandonedCount)}
                  text={(v) => v}
                  title={(v, i) => `${recent[i].contestName}: ${v} abandoned`}
                />
              </Strip>
            </Meteogram>
          </Card>
          <aside>
            <section className="side">
              <RadarKey title="Wasted submissions colour" low="few rejected tries" high="many" steps={WASTED_STEPS} />
            </section>
            <section className="side">
              <h2>Rating change bars</h2>
              <div className="legend mt-2">
                <Swatch color={radar[0]}>Gained rating</Swatch>
                <Swatch color={radar[4]}>Lost rating</Swatch>
              </div>
            </section>
          </aside>
        </div>
      ) : null}

      <Card
        title="Every contest, newest first"
        how="Order shows whether you solved problems in the expected A, B, C… sequence."
        className="mt-5"
      >
        <Rows
          noun="contests"
          headers={[
            "Contest",
            "Date",
            <>Rating<small>change</small></>,
            <>Solved<small>of tried</small></>,
            <>Wasted<small>rejected tries</small></>,
            <>Abandoned<small>problems</small></>,
            <>Order<small>A→B→C</small></>,
          ]}
          rows={all}
          cells={(x) => [
            x.contestName,
            <span className="sans">{fullDate(x.startedAt)}</span>,
            <span style={{ color: x.ratingDelta == null ? ink.dim : x.ratingDelta < 0 ? stateText.bad : stateText.good }}>
              {x.ratingDelta == null ? "unrated" : signed(x.ratingDelta)}
            </span>,
            `${x.problemsSolved} / ${x.problemsAttempted}`,
            x.wastedSubmissions,
            x.abandonedCount,
            <span className="sans" style={{ color: x.outOfOrder ? stateText.watch : ink.dim }}>
              {x.outOfOrder ? "Skipped around" : "In order"}
            </span>,
          ]}
          detail={(x) => <ContestDetail x={x} />}
        />
      </Card>
    </>
  );
}

const SEGMENT = [sun, "#d9a93b"];

function ContestDetail({ x }: { x: Responses["contests"]["contests"][number] }) {
  const mins: Record<string, number | undefined> = x.minutesPerProblem;
  const keys = [...new Set([...x.solveOrder, ...Object.keys(mins)])];
  const total = keys.reduce((s, k) => s + (mins[k] ?? 0), 0) || 1;
  const solved = new Set(x.solveOrder);
  return (
    <div className="flex flex-col gap-3">
      <div>
        <p className="how" style={{ marginTop: 0 }}>
          Minutes spent per problem, in the order you solved them. Unsolved problems are hatched.
        </p>
        <div
          className="flex h-7 rounded overflow-hidden mt-2"
          role="img"
          aria-label={keys.map((k) => `${k} ${minutes(mins[k])}`).join(", ")}
        >
          {keys.map((k, i) => (
            <div
              key={k}
              title={`Problem ${k}: ${minutes(mins[k])}${solved.has(k) ? "" : ", not solved"}`}
              className="flex items-center justify-center mono"
              style={{
                flex: Math.max(mins[k] ?? 0, total * 0.04),
                fontSize: 12,
                fontWeight: 600,
                color: solved.has(k) ? "#1d1405" : ink.text,
                background: solved.has(k)
                  ? SEGMENT[i % SEGMENT.length]
                  : `repeating-linear-gradient(135deg, ${ink.lineStrong} 0 6px, ${ink.raised} 6px 12px)`,
                borderRight: "2px solid " + ink.surface,
              }}
            >
              {k}
            </div>
          ))}
        </div>
        <div className="legend mt-2">
          {keys.map((k) => (
            <span key={k} className="mono">
              {k} {minutes(mins[k])}
              {solved.has(k) ? "" : " (unsolved)"}
              {x.outOfOrder && x.solveOrder.includes(k) && x.expectedOrder[x.solveOrder.indexOf(k)] !== k
                ? " (out of order)"
                : ""}
            </span>
          ))}
        </div>
      </div>
      {x.mistakeTags.length > 0 && (
        <div className="legend">
          <span style={{ color: ink.text }}>Causes seen in this contest:</span>
          {x.mistakeTags.map((t) => (
            <Swatch key={t} color={causeColor(t)}>
              {label(t)}
            </Swatch>
          ))}
        </div>
      )}
    </div>
  );
}

type Mix = Record<string, number>;
const mixOf = (b: { mistakeMix: unknown }) => b.mistakeMix as Mix;

export function Difficulty({ d }: { d: Responses["difficulty"] }) {
  const bands = d.bands.filter((b) => b.attempted > 0);
  const cols = bands.map((b) => (b.band === "unrated" ? "Unrated" : bandLabel(b.band)));
  const mine = bands.findIndex((b) => d.userRating != null && b.low <= d.userRating && d.userRating <= b.high);
  const cliffAt = bands.findIndex((b) => b.band === d.cliffBand);
  const tried = bands.reduce((s, b) => s + b.attempted, 0) || 1;
  const overall = bands.reduce((s, b) => s + b.firstAttemptAccuracy * b.attempted, 0) / tried;
  const total = (tag: string) => bands.reduce((s, x) => s + (mixOf(x)[tag] ?? 0), 0);
  const tags = [...new Set(bands.flatMap((b) => Object.keys(b.mistakeMix)))].sort((a, b) => total(b) - total(a));
  const shown = tags.slice(0, 4);
  const OTHER = "OTHER";
  const groupMix = (b: { mistakeMix: unknown }) => {
    const out: Mix = {};
    for (const [k, v] of Object.entries(mixOf(b))) {
      const key = shown.includes(k) ? k : OTHER;
      out[key] = (out[key] ?? 0) + v;
    }
    return out;
  };
  const mixColor = (k: string) => (k === OTHER ? ink.lineStrong : causeColor(k));
  const mixName = (k: string) => (k === OTHER ? "Other causes" : label(k));
  const mixPeak = Math.max(1, ...bands.map((b) => Object.values(mixOf(b)).reduce((s, v) => s + v, 0)));
  const cliff = bands[cliffAt];
  const before = bands[cliffAt - 1];

  return (
    <>
      <PanelHead
        title="Where problem difficulty starts to hurt"
        how="Problems grouped by their Codeforces rating. Every strip below shares the same rating axis, so read down a column to see everything about one difficulty band."
      />
      {cliff ? (
        <Outlook figure={bandLabel(cliff.band)} unit="your cliff" tone="severe">
          First-attempt accuracy falls to <b>{pct(cliff.firstAttemptAccuracy)}</b> on problems rated{" "}
          {bandLabel(cliff.band)}
          {before ? (
            <>
              , down from <b>{pct(before.firstAttemptAccuracy)}</b> one band lower
            </>
          ) : null}
          . This is the band to practise in.
        </Outlook>
      ) : bands.length ? (
        <Outlook figure={pct(overall)} unit="first-try overall" tone="watch">
          No sharp cliff: accuracy declines gradually as problems get harder. Your overall first-attempt accuracy is{" "}
          <b>{pct(overall)}</b>.
        </Outlook>
      ) : null}

      {!bands.length ? (
        <Empty title="No rated problems attempted yet">
          Difficulty bands appear once the handle has submissions on rated problems.
        </Empty>
      ) : (
        <div className="split">
          <Card
            title="Accuracy and effort by problem rating"
            how={
              <>
                {mine >= 0 && (
                  <>
                    Your current rating sits in the <b>{cols[mine]}</b> band.{" "}
                  </>
                )}
                Dashed line: your overall first-attempt accuracy ({pct(overall)}).
              </>
            }
          >
            <div className="legend mb-1">
              <Swatch color={sun}>First-attempt accuracy</Swatch>
              <Swatch color={sky}>Eventually solved</Swatch>
            </div>
            <Meteogram columns={cols} axisTitle="Problem rating" ariaLabel="Difficulty strip chart">
              <Strip title="Accuracy" sub="% of problems in the band" tall>
                <LineStrip
                  labels={cols}
                  format={pct}
                  reference={{ value: overall, label: `overall ${pct(overall)}` }}
                  series={[
                    { name: "First-attempt accuracy", color: sun, values: bands.map((b) => b.firstAttemptAccuracy) },
                    { name: "Eventually solved", color: sky, values: bands.map((b) => b.successRate) },
                  ]}
                  height={180}
                />
              </Strip>
              <Strip title="Signals" sub="cliff and your rating">
                <CellStrip
                  plain
                  values={bands.map((_, i) => i)}
                  text={(i) =>
                    i === cliffAt ? (
                      <b style={{ color: stateText.bad }}>Cliff</b>
                    ) : i === mine ? (
                      <span style={{ color: sun }}>You</span>
                    ) : (
                      ""
                    )
                  }
                />
              </Strip>
              <Strip title="Tries to solve" sub="average, solved problems">
                <CellStrip
                  values={bands.map((b) => b.avgAttemptsToSolve)}
                  color={(v) => trouble((v - 1) / 2.5)}
                  text={(v) => <span style={{ color: troubleInk((v - 1) / 2.5) }}>{v ? v.toFixed(1) : "—"}</span>}
                />
              </Strip>
              <Strip title="Solved / tried" sub="problems in band">
                <CellStrip
                  plain
                  values={bands.map((b) => b.attempted)}
                  text={(v, i) => `${bands[i].solved}/${v}`}
                  title={(v, i) => `${bands[i].solved} solved of ${v} tried`}
                />
              </Strip>
              <Strip title="Time to solve" sub="average">
                <CellStrip plain values={bands.map((b) => b.avgMinutesToSolve)} text={(v) => minutes(v)} />
              </Strip>
              <Strip title="Mistake mix" sub="causes in this band">
                <div className="meteo-cols" style={{ height: 120, alignItems: "end" }}>
                  {bands.map((b) => {
                    const mix = Object.entries(groupMix(b)).sort(
                      (x, y) => (x[0] === OTHER ? 99 : shown.indexOf(x[0])) - (y[0] === OTHER ? 99 : shown.indexOf(y[0])),
                    );
                    const sum = mix.reduce((s, [, v]) => s + v, 0);
                    return (
                      <div
                        key={b.band}
                        className="flex flex-col-reverse rounded-sm overflow-hidden mx-auto"
                        style={{ height: (sum / mixPeak) * 100 + "%", width: "56%", minHeight: sum ? 4 : 0 }}
                        title={mix.map(([k, v]) => `${mixName(k)}: ${v}`).join("\n")}
                        role="img"
                        aria-label={`${bandLabel(b.band)}: ${mix.map(([k, v]) => `${mixName(k)} ${v}`).join(", ") || "no mistakes"}`}
                      >
                        {mix.map(([k, v]) => (
                          <i key={k} style={{ flex: v, background: mixColor(k), borderTop: "1px solid " + ink.surface }} />
                        ))}
                      </div>
                    );
                  })}
                </div>
              </Strip>
            </Meteogram>
          </Card>
          <aside>
            <section className="side">
              <RadarKey title="Tries to solve colour" low="1 try" high="3.5+ tries" steps={["1", "1.5", "2", "3", "3.5+"]} />
            </section>
            <section className="side">
              <h2>Mistake mix key</h2>
              <p>Bar height is the number of tagged mistakes in the band. Your four most frequent causes get their own colour.</p>
              <table className="mt-3" style={{ fontSize: 13.5 }}>
                <thead>
                  <tr>
                    <th style={{ padding: "4px 0" }}>Cause</th>
                    <th className="num" style={{ padding: "4px 0" }}>Mistakes</th>
                  </tr>
                </thead>
                <tbody>
                  {[...shown, ...(tags.length > shown.length ? [OTHER] : [])].map((t) => (
                    <tr key={t}>
                      <td style={{ padding: "6px 0" }}>
                        <Swatch color={mixColor(t)}>{mixName(t)}</Swatch>
                      </td>
                      <td className="num" style={{ padding: "6px 0" }}>
                        {t === OTHER ? tags.slice(shown.length).reduce((s, x) => s + total(x), 0) : total(t)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          </aside>
        </div>
      )}
    </>
  );
}

export function Pressure({ d }: { d: Dashboard }) {
  const t = d.timepressure.data;
  const l = d.longitudinal.data;
  const buckets = t.buckets;
  const cols = buckets.map((b) => b.bucket.replace("-", "–"));
  const pen = t.rushPenalty ?? 0;
  const subs = buckets.reduce((s, b) => s + b.submissions, 0) || 1;
  const avgAcc = buckets.reduce((s, b) => s + b.firstAttemptAccuracy * b.submissions, 0) / subs;
  const windows = l.windows.slice(-24);
  const months = windows.map((w) => monthLabel(w.label));
  const shortMonths = windows.map((w) => {
    const [y, m] = w.label.split("-");
    return m && y ? `${m}/${y.slice(2)}` : w.label;
  });

  return (
    <>
      <PanelHead
        title="How you hold up as the contest clock runs"
        how="Submissions grouped by how many minutes into the contest they were made. Every strip shares the same time axis."
      />
      {buckets.length ? (
        <Outlook
          figure={(pen > 0 ? "−" : "+") + Math.abs(Math.round(pen * 100))}
          unit="percentage points"
          tone={pen > 0.3 ? "severe" : pen > 0.1 ? "watch" : "calm"}
        >
          First-try accuracy changes by <b>{Math.abs(Math.round(pen * 100))} percentage points</b> between{" "}
          minutes {cols[0]} and minutes {cols[cols.length - 1]} of a contest.{" "}
          {pen > 0.1
            ? "Late submissions are where your accuracy goes: after the first hour, re-read the statement and test edge cases before you submit."
            : "Your accuracy holds up well under time pressure."}
        </Outlook>
      ) : null}

      <div className="split">
        <Card
          title="Accuracy by contest minute"
          how="Points are first-attempt accuracy in each time window. Cells below show how many tries were rejected."
        >
          {!buckets.length ? (
            <Empty title="No contest submissions yet">Time pressure needs submissions made during live contests.</Empty>
          ) : (
            <Meteogram columns={cols} axisTitle="Minutes since start" ariaLabel="Time pressure strip chart">
              <Strip title="First-attempt accuracy" sub="% accepted on first try" tall>
                <LineStrip
                  labels={cols}
                  format={pct}
                  reference={{ value: avgAcc, label: `your average ${pct(avgAcc)}` }}
                  series={[
                    { name: "First-attempt accuracy", color: sun, values: buckets.map((b) => b.firstAttemptAccuracy) },
                  ]}
                  height={170}
                />
              </Strip>
              <Strip title="Wasted share" sub="rejected ÷ all tries">
                <CellStrip
                  values={buckets.map((b) => b.wastedShare)}
                  color={trouble}
                  text={(v) => <span style={{ color: troubleInk(v) }}>{pct(v)}</span>}
                />
              </Strip>
              <Strip title="Submissions" sub="count in window">
                <CellStrip plain values={buckets.map((b) => b.submissions)} text={(v) => num(v)} />
              </Strip>
              <Strip title="Most common cause" sub="in this window">
                <CellStrip
                  plain
                  values={buckets.map((_, i) => i)}
                  text={(i) => {
                    const tag = buckets[i].topMistakeTag;
                    return tag ? <Swatch color={causeColor(tag)}>{label(tag)}</Swatch> : "—";
                  }}
                />
              </Strip>
            </Meteogram>
          )}
        </Card>
        <aside>
          <section className="side">
            <RadarKey title="Wasted share colour" low="0% rejected" high="100%" steps={["0", "20", "40", "60", "80+"]} />
          </section>
          <section className="side">
            <h2>Why this matters</h2>
            <p>
              Accuracy that drops late in a contest usually means rushing: submitting a fix without re-reading the
              statement or testing edge cases.
            </p>
          </section>
        </aside>
      </div>

      <div className="split mt-5">
        <Card
          title={
            "Month by month" +
            (l.windows.length > windows.length ? `, last ${windows.length} of ${l.windows.length} months` : "")
          }
          how="Each column is one calendar month with at least one contest, labelled month/year. Hover a cell for details."
          right={d.longitudinal.stale ? <span className="sample">sample data · {l.handle}</span> : undefined}
        >
          {!windows.length ? (
            <Empty title="No monthly history yet">Monthly trends appear after contests in more than one month.</Empty>
          ) : (
            <Meteogram columns={shortMonths} axisTitle="Month" ariaLabel="Monthly trend strip chart">
              <Strip title="First-attempt accuracy" sub="% accepted on first try" tall>
                <LineStrip
                  labels={months}
                  format={pct}
                  series={[
                    { name: "First-attempt accuracy", color: sun, values: windows.map((w) => w.firstAttemptAccuracy) },
                  ]}
                  height={150}
                />
              </Strip>
              <Strip title="Rating change" sub="points over the month">
                <BarStrip
                  values={windows.map((w) => w.ratingDelta)}
                  format={signed}
                  colors={[radar[0], radar[4]]}
                  labels={months}
                  height={120}
                />
              </Strip>
              <Strip title="Wasted per contest" sub="rejected tries, average">
                <CellStrip
                  values={windows.map((w) => w.wastedPerContest)}
                  color={(v) => radar[wastedStep(v)]}
                  text={(v) => <span style={{ color: radarText[wastedStep(v)] }}>{v.toFixed(1)}</span>}
                  title={(v, i) => `${months[i]}: ${v.toFixed(1)} rejected tries per contest`}
                />
              </Strip>
              <Strip title="Contests" sub="in the month">
                <CellStrip plain values={windows.map((w) => w.contests)} text={(v) => v} />
              </Strip>
            </Meteogram>
          )}
        </Card>
        <aside>
          <section className="side">
            <h2>Consistency</h2>
            <p className="mono" style={{ fontSize: 28, color: ink.text, fontWeight: 600, margin: "2px 0" }}>
              {pct(l.consistencyScore)}
            </p>
            <p>How steady your monthly first-try accuracy is. 100% means the same every month; lower means big swings.</p>
          </section>
          <section className="side">
            <RadarKey title="Wasted per contest colour" low="0–1 tries" high="8+" steps={WASTED_STEPS} />
          </section>
          <section className="side">
            <h2>Causes on the move</h2>
            <p>Your first three months compared with your last three.</p>
            {(
              [
                ["improving", "Fading", stateText.good],
                ["persistent", "Still showing up", stateText.bad],
              ] as const
            ).map(([k, title, color]) => (
              <div key={k} className="mt-3">
                <b style={{ color, fontSize: 13.5 }}>{title}</b>
                {l[k].length ? (
                  <ul className="mt-1 flex flex-col gap-1" style={{ fontSize: 13.5 }}>
                    {l[k].map((tag) => (
                      <li key={tag}>
                        <Swatch color={causeColor(tag)}>{label(tag)}</Swatch>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p>None yet.</p>
                )}
              </div>
            ))}
          </section>
        </aside>
      </div>
    </>
  );
}
