import { CSSProperties, ReactNode } from "react";
import { radar, radarText, sun } from "./theme";

/** Panel opening: the question the panel answers and how to read it. */
export function PanelHead({
  title,
  how,
  aside,
}: {
  title: string;
  how: ReactNode;
  aside?: ReactNode;
}) {
  return (
    <div className="panel-head">
      <div>
        <h1>{title}</h1>
        <p className="how">{how}</p>
      </div>
      {aside}
    </div>
  );
}

export type Tone = "calm" | "watch" | "severe" | "neutral";
const toneColor: Record<Tone, string> = {
  calm: radar[0],
  watch: radar[2],
  severe: radar[4],
  neutral: sun,
};

/** The outlook band: one headline reading and the sentence that explains it. */
export function Outlook({
  figure,
  unit,
  tone = "neutral",
  children,
}: {
  figure: ReactNode;
  unit?: string;
  tone?: Tone;
  children: ReactNode;
}) {
  return (
    <div className="outlook" data-tone={tone} style={{ "--tone": toneColor[tone] } as CSSProperties}>
      <div className="outlook-figure">
        <span className="mono">{figure}</span>
        {unit && <small className="outlook-unit">{unit}</small>}
      </div>
      <p>{children}</p>
    </div>
  );
}

export function Card({
  title,
  how,
  children,
  className = "",
  right,
}: {
  title: string;
  how?: ReactNode;
  children: ReactNode;
  className?: string;
  right?: ReactNode;
}) {
  return (
    <section className={"card " + className}>
      {(title || how || right) && (
        <div className="card-head">
          <div>
            {title && <h2>{title}</h2>}
            {how && <p className="how">{how}</p>}
          </div>
          {right}
        </div>
      )}
      {children}
    </section>
  );
}

/** The printed key for the radar ramp. Never draw the ramp without it. */
export function RadarKey({
  title,
  low,
  high,
  steps,
}: {
  title: string;
  low: string;
  high: string;
  steps?: string[];
}) {
  return (
    <figure className="radar-key" aria-label={`${title}: green ${low}, red ${high}`}>
      <figcaption>{title}</figcaption>
      <div className="radar-key-bar">
        {radar.map((c, i) => (
          <span key={c} style={{ background: c, color: radarText[i] }}>
            {steps?.[i] ?? ""}
          </span>
        ))}
      </div>
      <div className="radar-key-ends">
        <span>{low}</span>
        <span>{high}</span>
      </div>
    </figure>
  );
}

/** Swatch + label row, used for every categorical legend. */
export function Swatch({ color, children }: { color: string; children: ReactNode }) {
  return (
    <span className="swatch">
      <i style={{ background: color }} aria-hidden />
      {children}
    </span>
  );
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="empty" role="note">
      <b>{title}</b>
      {children && <p>{children}</p>}
    </div>
  );
}

/* ------------------------------------------------------------ meteogram */
// Aligned strips that share one horizontal axis, like a forecast chart.

export function Meteogram({
  columns,
  axisTitle,
  note,
  children,
  ariaLabel,
}: {
  columns: string[];
  axisTitle: string;
  note?: ReactNode;
  children: ReactNode;
  ariaLabel: string;
}) {
  const dense = columns.length > 14;
  const every = Math.max(1, Math.ceil(columns.length / 12));
  return (
    <div
      className={"meteo" + (dense ? " dense" : "") + (columns.length > 6 ? " many" : "")}
      style={{ "--n": columns.length } as CSSProperties}
      role="group"
      aria-label={ariaLabel}
    >
      {children}
      <div className="meteo-row meteo-axis" aria-hidden>
        <div className="meteo-label">
          <b>{axisTitle} →</b>
        </div>
        <div className="meteo-body meteo-cols">
          {columns.map((c, i) => (
            <span key={c + i} className="mono">
              {i % every === 0 ? c : ""}
            </span>
          ))}
        </div>
      </div>
      {note && <p className="meteo-note">{note}</p>}
    </div>
  );
}

export function Strip({
  title,
  sub,
  children,
  tall,
}: {
  title: string;
  sub?: string;
  children: ReactNode;
  tall?: boolean;
}) {
  return (
    <div className={"meteo-row" + (tall ? " tall" : "")}>
      <div className="meteo-label">
        <b>{title}</b>
        {sub && <span>{sub}</span>}
      </div>
      <div className="meteo-body">{children}</div>
    </div>
  );
}

/** A line through column centres, with labelled points and optional reference. */
export function LineStrip({
  series,
  max = 1,
  min = 0,
  format,
  reference,
  labels,
  height = 150,
}: {
  series: { values: (number | null)[]; color: string; name: string }[];
  max?: number;
  min?: number;
  format: (v: number) => string;
  reference?: { value: number; label: string };
  labels: string[];
  height?: number;
}) {
  const n = labels.length;
  const x = (i: number) => ((i + 0.5) / n) * 100;
  const y = (v: number) => 100 - ((v - min) / (max - min || 1)) * 100;
  const showValues = n <= 14;
  return (
    <div className="line-strip" style={{ height }}>
      <div className="line-grid" aria-hidden>
        {[max, (max + min) / 2, min].map((g, gi) => (
          <span key={g} style={{ top: y(g) + "%" }}>
            {gi !== 1 && <em className="mono">{format(g)}</em>}
          </span>
        ))}
      </div>
      {reference && (
        <div className="line-ref" style={{ top: y(reference.value) + "%" }}>
          <em>{reference.label}</em>
        </div>
      )}
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden>
        {series.map((s) => {
          const pts = s.values
            .map((v, i) => (v == null || !isFinite(v) ? null : `${x(i)},${y(v)}`))
            .filter(Boolean)
            .join(" ");
          return (
            <polyline
              key={s.name}
              points={pts}
              fill="none"
              stroke={s.color}
              strokeWidth={2.5}
              vectorEffect="non-scaling-stroke"
              strokeLinejoin="round"
            />
          );
        })}
      </svg>
      {series.map((s, si) => {
        const nums = s.values.filter((v): v is number => v != null && isFinite(v));
        const hiV = Math.max(...nums);
        const loV = Math.min(...nums);
        return s.values.map((v, i) =>
          v == null || !isFinite(v) ? null : (
            <span
              key={s.name + i}
              className={"line-dot" + (i === 0 || i === n - 1 || v === hiV || v === loV ? " key" : "")}
              style={{ left: x(i) + "%", top: y(v) + "%", "--c": s.color } as CSSProperties}
              title={`${s.name}, ${labels[i]}: ${format(v)}`}
            >
              {showValues && si === 0 && <em className="mono">{format(v)}</em>}
            </span>
          ),
        );
      })}
    </div>
  );
}

/** One coloured cell per column, value printed inside. */
export function CellStrip({
  values,
  color,
  text,
  title,
  plain,
}: {
  values: (number | null)[];
  color?: (v: number) => string;
  text: (v: number, i: number) => ReactNode;
  title?: (v: number, i: number) => string;
  plain?: boolean;
}) {
  return (
    <div className="meteo-cols cells">
      {values.map((v, i) =>
        v == null ? (
          <span key={i} className="cell empty-cell" title="No data">
            —
          </span>
        ) : text(v, i) === "" ? (
          <span key={i} className="cell blank" aria-hidden />
        ) : (
          <span
            key={i}
            className={"cell mono" + (plain ? " plain" : "")}
            style={color ? { background: color(v) } : undefined}
            title={title?.(v, i)}
          >
            {text(v, i)}
          </span>
        ),
      )}
    </div>
  );
}

/** Diverging bars around a zero line, value printed at the bar end. */
export function BarStrip({
  values,
  format,
  height = 120,
  colors,
  labels,
}: {
  values: number[];
  format: (v: number) => string;
  height?: number;
  colors: [string, string];
  labels: string[];
}) {
  const peak = Math.max(1, ...values.map((v) => Math.abs(v)));
  const hasNeg = values.some((v) => v < 0);
  const zero = hasNeg ? 50 : 100;
  const showValues = values.length <= 24;
  const hiV = Math.max(...values);
  const loV = Math.min(...values);
  return (
    <div className="bar-strip meteo-cols" style={{ height }}>
      <i className="bar-zero" style={{ top: zero + "%" }} aria-hidden />
      {values.map((v, i) => {
        const h = (Math.abs(v) / peak) * (hasNeg ? 50 : 100);
        return (
          <span
            key={i}
            className={"bar-col" + (i === 0 || i === values.length - 1 || v === hiV || v === loV ? " key" : "")}
            title={`${labels[i]}: ${format(v)}`}
          >
            <i
              style={{
                top: (v >= 0 ? zero - h : zero) + "%",
                height: Math.max(h, 0.6) + "%",
                background: v >= 0 ? colors[0] : colors[1],
              }}
            />
            {showValues && (
              <em
                className="mono"
                style={v >= 0 ? { top: `calc(${zero - h}% - 18px)` } : { top: `calc(${zero + h}% + 2px)` }}
              >
                {format(v)}
              </em>
            )}
          </span>
        );
      })}
    </div>
  );
}

/* ----------------------------------------------------------- verdicts */
const VERDICT: Record<string, [string, string]> = {
  OK: ["AC", "Accepted"],
  WRONG_ANSWER: ["WA", "Wrong answer"],
  TIME_LIMIT_EXCEEDED: ["TLE", "Time limit exceeded"],
  RUNTIME_ERROR: ["RE", "Runtime error"],
  MEMORY_LIMIT_EXCEEDED: ["MLE", "Memory limit exceeded"],
  COMPILATION_ERROR: ["CE", "Compilation error"],
  IDLENESS_LIMIT_EXCEEDED: ["ILE", "Idleness limit exceeded"],
};

export function Verdicts({ items }: { items: string[] }) {
  return (
    <span className="verdicts" aria-label={items.map((v) => VERDICT[v]?.[1] ?? v).join(", then ")}>
      {items.map((v, i) => (
        <abbr key={i} title={VERDICT[v]?.[1] ?? v} className={"verdict mono " + (v === "OK" ? "ok" : "fail")}>
          {VERDICT[v]?.[0] ?? v.slice(0, 3)}
        </abbr>
      ))}
    </span>
  );
}

export function TrendIcon({ trend }: { trend: string }) {
  const d =
    trend === "improving" ? "M2 4l5 5 3-3 4 4" : trend === "worsening" ? "M2 12l5-5 3 3 4-4" : "M2 8h12";
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d={d} />
    </svg>
  );
}
