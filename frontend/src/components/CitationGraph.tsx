"use client";

import { ArrowDownLeft, ArrowUpRight, Network } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Alert, Badge, Card, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

export type Treatment = "overruled" | "doubted" | "referred" | "distinguished" | "followed" | null;
interface Node {
  id: number; title: string; year: string; citation: string | null; cited_by: number; treatment?: Treatment; parallels?: string[];
  quote?: string | null; court?: string; binding?: boolean | null; binding_note?: string;
}
interface Outside { citation: string; parallels: string[]; case_name: string; year: number | null; cited_by: number; treatment: Treatment; quote?: string | null }
interface Overruled { id: number | null; title: string; year: string; citation: string | null; treatment: Treatment; quote?: string | null }
interface Graph { judgment: Node; cited_by: Node[]; cites: Node[]; not_in_library?: Outside[]; overrules?: Overruled[]; unlinked_citations: number; note: string }

/** The word written next to the citation in the citing judgment: a quick label, the citator confirms it. */
export function TreatmentBadge({ t }: { t?: Treatment }) {
  if (!t) return null;
  const tone = t === "overruled" ? "bad" : t === "doubted" || t === "referred" ? "warn" : t === "followed" ? "good" : "neutral";
  return <Badge tone={tone}>{t === "referred" ? "referred to a larger bench" : t}</Badge>;
}

/** What the citing judgment says, and whether its "overruled" can bind (court and bench, as in the citator). */
export function TreatmentProof({ quote, binding, note }: { quote?: string | null; binding?: boolean | null; note?: string }) {
  if (!quote && binding === undefined) return null;
  return (
    <div className="mt-1 space-y-1">
      {binding === false && <div className="text-xs text-warn-ink">Not binding: {note}</div>}
      {binding === null && <div className="text-xs text-warn-ink">{note}</div>}
      {quote && (
        <details className="text-xs text-ink-2" onClick={(e) => e.stopPropagation()}>
          <summary className="cursor-pointer text-brand dark:text-accent">What it says</summary>
          <p className="mt-1 rounded-md bg-surface-2 p-2 italic">{quote}</p>
        </details>
      )}
    </div>
  );
}

/** One judgment between the authorities it relies on and the later judgments that cite it. */
export function CitationGraph({ docId, onOpen }: { docId: number; onOpen: (n: Node) => void }) {
  const [g, setG] = useState<Graph | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let off = false;
    api<Graph>(`/api/judgments/${docId}/citations`).then((r) => { if (!off) setG(r); }).catch((e) => { if (!off) setError(e.message); });
    return () => { off = true; };
  }, [docId]);
  if (error) return <Alert tone="bad">{error}</Alert>;
  if (!g || g.judgment.id !== docId) return <Card><Spinner label="Reading the citation graph…" /></Card>;

  // later citations per decade: how the judgment's use has run over time
  const decades = new Map<string, number>();
  for (const c of g.cited_by) if (c.year) decades.set(`${c.year.slice(0, 3)}0s`, (decades.get(`${c.year.slice(0, 3)}0s`) ?? 0) + 1);
  const rows = [...decades.entries()].sort();
  const max = Math.max(1, ...rows.map(([, n]) => n));
  const also = (g.judgment.parallels ?? []).filter((p) => p !== g.judgment.citation);
  const outside = g.not_in_library ?? [];

  return (
    <Card title={<span className="flex items-center gap-2"><Network className="h-4 w-4 text-muted" />Precedent graph · {g.judgment.title} ({g.judgment.year})</span>}>
      <div className="grid gap-6 lg:grid-cols-[1fr_auto_1fr]">
        <div className="min-w-0 space-y-5">
          <Column title={`Relies on (${g.cites.length})`} icon={ArrowDownLeft} nodes={g.cites} onOpen={onOpen} empty="No cited judgment matched in the library." />
          {outside.length > 0 && <OutsideList items={outside} />}
        </div>
        <div className="flex flex-col items-center justify-center gap-2 rounded-xl border-2 border-accent px-5 py-4 text-center lg:w-56">
          <div className="text-sm font-semibold text-ink">{g.judgment.title}</div>
          <div className="text-xs text-ink-2">{g.judgment.year}{g.judgment.citation && ` · ${g.judgment.citation}`}</div>
          {also.length > 0 && <div className="text-xs text-muted">also {also.slice(0, 3).join(" · ")}</div>}
          <Badge tone="accent">cited by {g.cited_by.length} in the library</Badge>
          {(g.overrules ?? []).length > 0 && (
            <div className="mt-2 w-full text-left">
              <div className="text-xs font-medium uppercase tracking-wide text-ink-2">This judgment overrules / doubts</div>
              <ul className="mt-1 space-y-1">
                {(g.overrules ?? []).slice(0, 8).map((o, i) => (
                  <li key={i} className="text-xs">
                    <span className="flex items-start justify-between gap-1">
                      {o.id ? <button onClick={() => onOpen({ id: o.id!, title: o.title, year: o.year, citation: o.citation, cited_by: 0 })} className="truncate text-left text-brand hover:underline dark:text-accent">{o.title}</button>
                        : <Link href={`/precedent?q=${encodeURIComponent(o.citation ?? o.title)}`} className="truncate text-brand hover:underline dark:text-accent">{o.title}</Link>}
                      <TreatmentBadge t={o.treatment} />
                    </span>
                    <TreatmentProof quote={o.quote} />
                  </li>
                ))}
              </ul>
            </div>
          )}
          {rows.length > 0 && (
            <ul className="mt-2 w-full space-y-1" aria-label="Later citations by decade">
              {rows.map(([d, n]) => (
                <li key={d} className="grid grid-cols-[3rem_1fr_2rem] items-center gap-2 text-xs" title={`${d}: ${n}`}>
                  <span className="text-ink-2">{d}</span>
                  <span className="h-2 rounded-r bg-surface-2"><span className="block h-full rounded-r bg-series" style={{ width: `${(100 * n) / max}%` }} /></span>
                  <span className="text-right tabular-nums text-ink">{n}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <Column title={`Cited by (${g.cited_by.length})`} icon={ArrowUpRight} nodes={g.cited_by} onOpen={onOpen} empty="Not cited by any judgment in the library." />
      </div>
      <p className="mt-4 text-xs text-muted">{g.note}{g.unlinked_citations > 0 && !outside.length && ` ${g.unlinked_citations} of this judgment's citations could not be matched.`}</p>
    </Card>
  );
}

function Column({ title, icon: Icon, nodes, onOpen, empty }: { title: string; icon: typeof Network; nodes: Node[]; onOpen: (n: Node) => void; empty: string }) {
  const [all, setAll] = useState(false);
  const shown = all ? nodes : nodes.slice(0, 12);
  return (
    <div className="min-w-0">
      <div className="mb-2 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wide text-ink-2"><Icon className="h-3.5 w-3.5" />{title}</div>
      {nodes.length ? (
        <ul className="space-y-1.5">
          {shown.map((n) => (
            <li key={n.id}>
              <div className="rounded-lg border border-line px-3 py-2 hover:border-brand/40 hover:bg-surface-2/60">
                <button onClick={() => onOpen(n)} className="w-full text-left">
                  <div className="flex items-start justify-between gap-2"><span className="truncate text-sm text-ink">{n.title}</span><TreatmentBadge t={n.treatment} /></div>
                  <div className="text-xs text-muted">{n.court && `${n.court} · `}{n.year}{n.citation && ` · ${n.citation}`}{n.cited_by > 0 && ` · cited ${n.cited_by}×`}</div>
                </button>
                <TreatmentProof quote={n.quote} binding={n.binding} note={n.binding_note} />
              </div>
            </li>
          ))}
        </ul>
      ) : <p className="text-sm text-muted">{empty}</p>}
      {nodes.length > 12 && <button onClick={() => setAll(!all)} className="mt-2 text-xs font-medium text-brand hover:underline dark:text-accent">{all ? "Show fewer" : `Show all ${nodes.length}`}</button>}
    </div>
  );
}

/** Authorities whose text is not in the library: known from their citations and from the judgments citing them. */
function OutsideList({ items }: { items: Outside[] }) {
  const [all, setAll] = useState(false);
  const shown = all ? items : items.slice(0, 8);
  return (
    <div className="min-w-0">
      <div className="mb-2 text-xs font-medium uppercase tracking-wide text-ink-2">Cited, text not in the library ({items.length})</div>
      <ul className="space-y-1.5">
        {shown.map((c) => (
          <li key={c.citation}>
            <Link href={`/precedent?q=${encodeURIComponent(c.citation)}`} className="block rounded-lg border border-dashed border-line px-3 py-2 hover:border-brand/40 hover:bg-surface-2/60">
              <div className="flex items-start justify-between gap-2"><span className="truncate text-sm text-ink">{c.case_name || c.citation}</span><TreatmentBadge t={c.treatment} /></div>
              <div className="text-xs text-muted">{[c.citation, ...c.parallels.filter((p) => p !== c.citation).slice(0, 2)].join(" · ")}{c.cited_by > 1 && ` · cited by ${c.cited_by} library judgments`}</div>
            </Link>
            <TreatmentProof quote={c.quote} />
          </li>
        ))}
      </ul>
      {items.length > 8 && <button onClick={() => setAll(!all)} className="mt-2 text-xs font-medium text-brand hover:underline dark:text-accent">{all ? "Show fewer" : `Show all ${items.length}`}</button>}
    </div>
  );
}
