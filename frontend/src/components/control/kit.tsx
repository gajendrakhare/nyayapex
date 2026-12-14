"use client";

import clsx from "clsx";
import { useState, type ReactNode } from "react";

export const usd = (n: number) => `$${n.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
export const num = (n: number) => n.toLocaleString("en-IN");
export const when = (d: string | null | undefined) => (d ? new Date(d + (d.endsWith("Z") ? "" : "Z")).toLocaleString("en-IN", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "—");

/** A headline number with a short label and an optional sub-line. */
export function Stat({ label, value, sub, tone }: { label: string; value: ReactNode; sub?: ReactNode; tone?: "warn" | "bad" }) {
  return (
    <div className="rounded-xl border border-line bg-surface p-4">
      <div className="text-xs font-medium text-muted">{label}</div>
      <div className={clsx("mt-1 text-2xl font-semibold tabular-nums", tone === "bad" ? "text-bad-ink" : tone === "warn" ? "text-warn-ink" : "text-ink")}>{value}</div>
      {sub && <div className="mt-0.5 text-xs text-ink-2">{sub}</div>}
    </div>
  );
}

export interface Point { day: string; value: number; count: number }

/** One series over days: thin bars from a shared baseline, hover shows the exact value. Single hue, no legend. */
export function DayBars({ points, format, label }: { points: Point[]; format: (p: Point) => string; label: string }) {
  const [hover, setHover] = useState<number | null>(null);
  const W = 600, H = 140, pad = 4;
  const max = Math.max(...points.map((p) => p.value), 0);
  const bw = W / points.length;
  const total = points.reduce((s, p) => s + p.value, 0);
  const h = hover !== null ? points[hover] : null;
  return (
    <div>
      <div className="mb-2 flex items-baseline justify-between gap-2 text-xs">
        <span className="text-ink-2">{label}</span>
        <span className="tabular-nums text-ink">{h ? `${new Date(h.day).toLocaleDateString("en-IN", { day: "2-digit", month: "short" })}: ${format(h)}` : `Peak ${max ? format(points.find((p) => p.value === max)!) : "—"}`}</span>
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} className="h-36 w-full" role="img" aria-label={`${label}, last ${points.length} days, total ${total}`} onMouseLeave={() => setHover(null)}>
        <line x1={0} x2={W} y1={H - 0.5} y2={H - 0.5} className="stroke-line" strokeWidth={1} />
        {points.map((p, i) => {
          const bh = max ? Math.max(p.value > 0 ? 2 : 0, ((H - pad) * p.value) / max) : 0;
          return (
            <g key={p.day} onMouseEnter={() => setHover(i)}>
              <rect x={i * bw} y={0} width={bw} height={H} fill="transparent" />
              <rect x={i * bw + 1} y={H - bh} width={Math.max(1, bw - 2)} height={bh} rx={Math.min(4, bw / 3)}
                className={clsx(hover === i ? "fill-accent" : "fill-brand")} opacity={hover === null || hover === i ? 1 : 0.55} />
            </g>
          );
        })}
      </svg>
      <div className="mt-1 flex justify-between text-[11px] text-muted">
        <span>{new Date(points[0]?.day ?? Date.now()).toLocaleDateString("en-IN", { day: "2-digit", month: "short" })}</span>
        <span>today</span>
      </div>
    </div>
  );
}

/** Ranked magnitudes (spend by feature, by model): horizontal bars, value labelled at the end. */
export function RankBars({ rows, value, label }: { rows: { name: string }[]; value: (r: never) => number; label: (r: never) => string }) {
  const vals = rows.map((r) => value(r as never));
  const max = Math.max(...vals, 0);
  if (!rows.length) return <p className="text-sm text-muted">No data yet.</p>;
  return (
    <ul className="space-y-2">
      {rows.map((r, i) => (
        <li key={r.name} className="text-sm" title={label(r as never)}>
          <div className="mb-0.5 flex justify-between gap-2"><span className="truncate text-ink">{r.name}</span><span className="shrink-0 tabular-nums text-ink-2">{label(r as never)}</span></div>
          <div className="h-2 rounded-full bg-surface-2"><div className="h-2 rounded-full bg-brand" style={{ width: `${max ? Math.max(2, (100 * vals[i]) / max) : 0}%` }} /></div>
        </li>
      ))}
    </ul>
  );
}

export function Panel({ title, actions, children, className }: { title: ReactNode; actions?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={clsx("rounded-xl border border-line bg-surface", className)}>
      <header className="flex items-center justify-between gap-2 border-b border-line px-4 py-3">
        <h2 className="text-sm font-semibold text-ink">{title}</h2>{actions}
      </header>
      <div className="p-4">{children}</div>
    </section>
  );
}
