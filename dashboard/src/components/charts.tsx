import type { CSSProperties, ReactNode } from "react";
import { compact } from "@/lib/meter";

// The charts of the Insights page, the same kinds GWUA draws: lines over a ruled plot, two marks with the gap between
// them, bars on one scale. They are plain markup, so the page renders on the server; a mark that carries `data-tip`
// shows its real numbers under the pointer (PointTip).

/** The bright marks (globals.css). */
export const HUE = {
  cyan: "var(--c-cyan)",
  lime: "var(--c-lime)",
  amber: "var(--c-amber)",
  violet: "var(--c-violet)",
  coral: "var(--c-coral)",
  slate: "var(--c-slate)",
  blue: "var(--c-blue)",
} as const;
export const PALETTE = [HUE.violet, HUE.cyan, HUE.lime, HUE.amber, HUE.coral, HUE.blue];

/** A mark's colour, handed down as --c, with any other custom properties it needs. */
export function tint(colour: string, more: Record<string, string | number> = {}): CSSProperties {
  return { "--c": colour, ...more } as CSSProperties;
}

const share = (n: number) => String(Number.isFinite(n) ? n : 0);
export const num = (n: number) => n.toLocaleString("en-IN", { maximumFractionDigits: 1 });

/** A scale that ends on a round number and has four even steps. */
export function scale(max: number): { top: number; ticks: number[] } {
  const need = Math.max(max, 1) / 4;
  const pow = 10 ** Math.floor(Math.log10(need));
  const steps = need <= 10 ? [1, 2, 3, 4, 5, 10] : [1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 7.5, 10].map((m) => m * pow);
  const step = steps.find((s) => s >= need) ?? need;
  return { top: step * 4, ticks: [0, 1, 2, 3, 4].map((i) => i * step) };
}

/** `sub` marks a card that sits under a section heading of its own, so its title is one level down. */
export function Card({ title, take, sub = false, children }: { title: string; take?: ReactNode; sub?: boolean; children: ReactNode }) {
  const Title = sub ? "h3" : "h2";
  return (
    <section className="card" aria-label={title}>
      <div className="card-head">
        <Title>{title}</Title>
        {take ? <span className="take">{take}</span> : null}
      </div>
      {children}
    </section>
  );
}

export function Empty({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="empty">
      <p>{title}</p>
      {hint ? <p className="empty-hint">{hint}</p> : null}
    </div>
  );
}

/** The names of the colours in a chart. `faded` marks the lighter of two shapes in one hue. */
export function Key({ items }: { items: [colour: string, name: string][] }) {
  return (
    <ul className="key">
      {items.map(([colour, name]) => (
        <li key={name}>
          <i style={tint(colour)} />
          {name}
        </li>
      ))}
    </ul>
  );
}

/** One bar split into parts, each as wide as its share, with a count under each part. */
export function Shares({ parts, unit }: { parts: { name: string; n: number; colour: string }[]; unit: string }) {
  const sum = parts.reduce((n, p) => n + p.n, 0);
  const tip = (p: { name: string; n: number }) => `${p.name}\n${num(p.n)} of ${num(sum)} ${unit}`;
  return (
    <>
      <div className="sharebar" role="img" aria-label={parts.map((p) => `${p.name} ${p.n}`).join(", ")}>
        {parts.map((p) => (p.n ? <i key={p.name} data-tip={tip(p)} style={tint(p.colour, { "--n": share(p.n) })} /> : null))}
      </div>
      <ul className="sharekey">
        {parts.map((p) => (
          <li key={p.name} data-tip={tip(p)} style={tint(p.colour)}>
            <b>{num(p.n)}</b>
            <span>
              <i aria-hidden="true" />
              {p.name}
            </span>
          </li>
        ))}
      </ul>
    </>
  );
}

type Series = { name: string; colour: string; values: number[]; area?: boolean };

/** Lines over a ruled plot. The shapes are drawn in a stretched SVG; numbers and points are plain elements so they stay crisp. */
export function LineChart({ labels, series, sub, subName, mark }: { labels: string[]; series: Series[]; sub?: string[]; subName?: string; mark?: { value: number; label: string } }) {
  const all = series.reduce((list: number[], s) => list.concat(s.values), mark ? [mark.value] : []);
  const { top, ticks } = scale(Math.max(0, ...all));
  const n = labels.length;
  const x = (i: number) => (n > 1 ? (i / (n - 1)) * 100 : 50);
  const up = (v: number) => (v / top) * 100;
  const words = series.map((s) => `${s.name}: ${s.values.map((v, i) => `${labels[i]} ${num(v)}`).join(", ")}`).join(". ");
  const band = n > 1 ? 100 / (n - 1) : 100;
  const point = (i: number) => [labels[i], ...series.map((s) => `${s.name}: ${num(s.values[i])}`), ...(sub && subName ? [`${subName}: ${sub[i]}`] : []), ...(mark ? [mark.label] : [])].join("\n");
  return (
    <div className="lc">
      <div className="lc-y" aria-hidden="true">
        {ticks
          .slice()
          .reverse()
          .map((t) => (
            <span key={t}>{compact(t)}</span>
          ))}
      </div>
      <div className="lc-plot" role="img" aria-label={words + (mark ? `. ${mark.label}` : "")}>
        {ticks.map((t) => (
          <span key={`h${t}`} className="lc-h" style={{ bottom: `${up(t)}%` }} />
        ))}
        {labels.map((_, i) => (
          <span key={`v${i}`} className="lc-v" style={{ left: `${x(i)}%` }} />
        ))}
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          {series.map((s) => {
            const points = s.values.map((v, i) => `${x(i).toFixed(2)},${(100 - up(v)).toFixed(2)}`).join(" ");
            return (
              <g key={s.name} style={tint(s.colour)}>
                {s.area && n > 1 ? <polygon className="lc-area" points={`${x(0)},100 ${points} ${x(n - 1)},100`} /> : null}
                <polyline className="lc-line" points={points} />
              </g>
            );
          })}
        </svg>
        {mark ? <span className="lc-mark" style={{ bottom: `${up(mark.value)}%` }} /> : null}
        {series.map((s) => s.values.map((v, i) => <span key={s.name + i} className="lc-dot" style={tint(s.colour, { left: `${x(i)}%`, bottom: `${up(v)}%` })} />))}
        {labels.map((_, i) => (
          <span key={`p${i}`} className="lc-hit" data-tip={point(i)} style={{ left: `${x(i)}%`, width: `${band}%` }} />
        ))}
      </div>
      <div className={sub ? "lc-x two" : "lc-x"} aria-hidden="true">
        {labels.map((l, i) => (
          <span key={i} style={{ left: `${x(i)}%` }}>
            {l}
            {sub ? <b>{sub[i]}</b> : null}
          </span>
        ))}
      </div>
    </div>
  );
}

export type Pair = { name: string; a: number; b: number; note: string; mark?: string };

/** Two marks on a ruled scale for each row; the line between them is the gap that matters. */
export function DotPlot({ rows, from, to }: { rows: Pair[]; from: [colour: string, name: string]; to: [colour: string, name: string] }) {
  const { top, ticks } = scale(Math.max(...rows.map((r) => Math.max(r.a, r.b))));
  const at = (v: number) => `${(v / top) * 100}%`;
  return (
    <>
      <div className="dp" role="img" aria-label={rows.map((r) => `${r.name}: ${from[1].toLowerCase()} ${num(r.a)}, ${to[1].toLowerCase()} ${num(r.b)}`).join("; ")}>
        {rows.map((r) => (
          <div key={r.name} className="dp-row" data-tip={`${r.name}\n${from[1]}: ${num(r.a)}\n${to[1]}: ${num(r.b)}\nGap: ${num(Math.abs(r.b - r.a))}`}>
            <span className="dp-name">
              {r.mark ? <i className="stream-mark" style={{ background: r.mark }} aria-hidden="true" /> : null}
              <span className="truncate">{r.name}</span>
            </span>
            <span className="dp-track">
              {ticks.map((t) => (
                <i key={t} className="dp-tick" style={{ left: at(t) }} />
              ))}
              <i className="dp-gap" style={{ left: at(Math.min(r.a, r.b)), width: at(Math.abs(r.b - r.a)) }} />
              <i className="dp-dot" style={tint(to[0], { left: at(r.b) })} />
              <i className="dp-dot" style={tint(from[0], { left: at(r.a) })} />
            </span>
            <span className="dp-note">{r.note}</span>
          </div>
        ))}
        <div className="dp-row dp-axis" aria-hidden="true">
          <span />
          <span className="dp-track">
            {ticks.map((t) => (
              <em key={t} style={{ left: at(t) }}>
                {compact(t)}
              </em>
            ))}
          </span>
          <span />
        </div>
      </div>
      <Key items={[from, to]} />
    </>
  );
}

/** Bars on one scale, each with its number and a note. */
export function Rows({ rows }: { rows: { name: string; n: number; colour: string; note?: string; tip?: string }[] }) {
  const top = Math.max(1, ...rows.map((r) => r.n));
  return (
    <ul className="rows">
      {rows.map((r) => (
        <li key={r.name} data-tip={r.tip ?? `${r.name}: ${num(r.n)}${r.note ? ` ${r.note}` : ""}`}>
          <span className="truncate">{r.name}</span>
          <span className="rows-track" aria-hidden="true">
            <i style={tint(r.colour, { "--n": share((r.n / top) * 100) })} />
          </span>
          <span className="rows-val">
            {compact(r.n)}
            {r.note ? <small>{r.note}</small> : null}
          </span>
        </li>
      ))}
    </ul>
  );
}
