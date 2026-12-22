"use client";

import clsx from "clsx";
import { AlertTriangle, CheckCircle2, HelpCircle, Scale, Split, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { CitationGraph, TreatmentBadge, TreatmentProof, type Treatment } from "@/components/CitationGraph";
import { Citator } from "@/components/Citator";
import { Alert, Badge, Button, Card, Empty, Input, PageHeader } from "@/components/ui";
import { api } from "@/lib/api";
import { useQueryParam } from "@/lib/hooks";

interface Result {
  query: string;
  citation: { citation: string; reporter: string; case_name: string } | null;
  status: "Good Law" | "Overruled" | "Distinguished" | "Doubtful" | "Unverified";
  strength: string;
  citing_documents: number;
  treatments: { status: string; document_id: number; page: number; context: string }[];
  risk: string | null;
  note: string;
  judgment_id: number | null;
  graph: {
    citation: string; parallels: string[]; case_name: string; year: number | null; cited_by: number; in_library: boolean;
    treatments: Partial<Record<NonNullable<Treatment>, number>>;
    reference?: { by: string; year: string; document_id: number; answered: boolean; answered_by: string | null; answered_year: string | null; answer: string | null };
    citing: { id: number; title: string; year: string; court: string; treatment: Treatment; quote?: string | null; binding?: boolean | null; binding_note?: string }[];
  } | null;
}

/** Whole-judgment signal only: the proposition-level check below says which holding was treated how. */
const SHOWN: Record<Result["status"], string> = {
  "Good Law": "Followed in later judgments", "Overruled": "Overruling indicated", "Distinguished": "Distinguished",
  "Doubtful": "Doubted / referred", "Unverified": "Could not be confirmed",
};

const META = {
  "Good Law": { icon: CheckCircle2, ink: "text-good-ink", ring: "border-good/50" },
  "Overruled": { icon: XCircle, ink: "text-bad-ink", ring: "border-bad/60" },
  "Distinguished": { icon: Split, ink: "text-ink", ring: "border-line" },
  "Doubtful": { icon: AlertTriangle, ink: "text-warn-ink", ring: "border-warn/60" },
  "Unverified": { icon: HelpCircle, ink: "text-ink-2", ring: "border-line" },
};

export default function PrecedentPage() {
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(false);
  const [res, setRes] = useState<Result | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function check(query = q) {
    setLoading(true); setError(null);
    try { setRes(await api<Result>("/api/precedent", { method: "POST", json: { query } })); }
    catch (e) { setError((e as Error).message); }
    setLoading(false);
  }

  const urlQ = useQueryParam("q");
  const [seenQ, setSeenQ] = useState<string | null>(null);
  if (urlQ && urlQ !== seenQ) { setSeenQ(urlQ); setQ(urlQ); setLoading(true); }
  useEffect(() => {
    if (!urlQ) return;
    let cancelled = false;
    api<Result>("/api/precedent", { method: "POST", json: { query: urlQ } })
      .then((r) => { if (!cancelled) setRes(r); }).catch((e) => { if (!cancelled) setError(e.message); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [urlQ]);

  const m = res ? META[res.status] : null;
  const docParam = useQueryParam("doc");
  const [graphDoc, setGraphDoc] = useState<number | null>(null);
  const shownDoc = graphDoc ?? (docParam ? Number(docParam) : null);

  return (
    <>
      <PageHeader title="Precedent Validator" subtitle="How later judgments treated this one — checked proposition by proposition, with bench strength and court hierarchy." />
      {shownDoc && <div className="mb-6 space-y-4"><CitationGraph docId={shownDoc} onOpen={(n) => setGraphDoc(n.id)} />{!res && <Citator docId={shownDoc} />}</div>}
      <Card>
        <form onSubmit={(e) => { e.preventDefault(); if (q.trim()) check(q); }} className="flex flex-col gap-2 sm:flex-row">
          <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="(2017) 10 SCC 1   ·   AIR 1973 SC 1461   ·   MANU/SC/0445/1973" className="py-2.5 font-mono" />
          <Button type="submit" loading={loading} disabled={!q.trim()}>Validate</Button>
        </form>
      </Card>

      <div className="mt-6 space-y-6">
        {error && <Alert tone="bad">{error}</Alert>}
        {res && m && (
          <>
            <div className={clsx("rounded-xl border-2 bg-surface p-5", m.ring)}>
              <div className="flex flex-wrap items-center gap-4">
                <m.icon className={clsx("h-10 w-10", m.ink)} />
                <div className="flex-1">
                  <div className={clsx("text-2xl font-semibold", m.ink)}>{SHOWN[res.status]}</div>
                  <div className="text-xs text-muted">Quick signal for the whole judgment (wording near the citation). A judgment can stand on one point and be overruled on another: use the proposition-level check.</div>
                  <div className="font-mono text-sm text-ink-2">{res.citation?.citation ?? res.query}{res.citation?.case_name ? ` — ${res.citation.case_name}` : ""}</div>
                </div>
                <div className="text-right">
                  <div className="text-xs text-muted">Citation strength</div>
                  <div className="font-medium text-ink">{res.strength}</div>
                  <div className="text-xs text-muted">{res.citing_documents} citing document(s)</div>
                </div>
              </div>
              {res.risk && <div className="mt-4"><Alert tone={res.status === "Overruled" ? "bad" : "warn"}>{res.risk}</Alert></div>}
            </div>

            {res.graph && <GraphCard g={res.graph} onOpen={(id) => { setGraphDoc(id); window.scrollTo({ top: 0, behavior: "smooth" }); }} />}

            {res.judgment_id && <Citator docId={res.judgment_id} />}

            <Card title="Wording near the citation (quick scan)" pad={false}>
              {res.treatments.length ? (
                <ul className="divide-y divide-line">
                  {res.treatments.map((t, i) => (
                    <li key={i} className="px-5 py-4">
                      <div className="mb-1.5 flex items-center gap-2">
                        <Badge tone={t.status === "Overruled" ? "bad" : t.status === "Doubtful" ? "warn" : t.status === "Good Law" ? "good" : "neutral"}>{SHOWN[t.status as Result["status"]] ?? t.status}</Badge>
                        <span className="text-xs text-muted">doc:{t.document_id} · p.{t.page}</span>
                      </div>
                      <p className="text-sm text-ink-2">{t.context}</p>
                    </li>
                  ))}
                </ul>
              ) : <Empty icon={Scale} title="No treatment found in your library" />}
            </Card>
            <p className="text-xs text-muted">{res.note}</p>
          </>
        )}
      </div>
    </>
  );
}

/** What the citation graph knows about the cited judgment, even when its own text is not in the library. */
function GraphCard({ g, onOpen }: { g: NonNullable<Result["graph"]>; onOpen: (id: number) => void }) {
  const [all, setAll] = useState(false);
  const shown = all ? g.citing : g.citing.slice(0, 10);
  const labels = Object.entries(g.treatments).filter(([, n]) => n);
  return (
    <Card title="In the citation graph">
      <div className="space-y-1 text-sm">
        {g.case_name && <div className="font-medium text-ink">{g.case_name}</div>}
        <div className="font-mono text-xs text-ink-2">{g.parallels.join("  ·  ")}</div>
        <div className="text-ink-2">
          Cited by <span className="font-semibold text-ink">{g.cited_by}</span> library judgment{g.cited_by === 1 ? "" : "s"}
          {!g.in_library && " · its own text is not in the library yet"}
        </div>
        {labels.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5 pt-1">
            {labels.map(([t, n]) => <span key={t} className="inline-flex items-center gap-1"><TreatmentBadge t={t as Treatment} /><span className="text-xs text-muted">×{n}</span></span>)}
          </div>
        )}
      </div>
      {g.reference && (
        <div className="mt-3">
          <Alert tone={g.reference.answered ? "info" : "warn"}>
            Referred to a larger Bench in {g.reference.by} ({g.reference.year}).{" "}
            {g.reference.answered
              ? `Later ${g.reference.answer} by the Supreme Court in ${g.reference.answered_by} (${g.reference.answered_year}).`
              : "No later Supreme Court judgment deciding the reference is in the library: check whether it is pending."}
          </Alert>
        </div>
      )}
      {g.citing.length > 0 && (
        <ul className="mt-4 divide-y divide-line rounded-lg border border-line">
          {shown.map((c) => (
            <li key={c.id} className="px-3 py-2">
              <button onClick={() => onOpen(c.id)} className="flex w-full items-center justify-between gap-3 text-left hover:opacity-80">
                <span className="min-w-0"><span className="block truncate text-sm text-ink">{c.title}</span><span className="text-xs text-muted">{c.court === "DHC" ? "Delhi HC" : c.court} · {c.year}</span></span>
                <TreatmentBadge t={c.treatment} />
              </button>
              <TreatmentProof quote={c.quote} binding={c.binding} note={c.binding_note} />
            </li>
          ))}
        </ul>
      )}
      {g.citing.length > 10 && <button onClick={() => setAll(!all)} className="mt-2 text-xs font-medium text-brand hover:underline dark:text-accent">{all ? "Show fewer" : `Show all ${g.citing.length}`}</button>}
      <p className="mt-3 text-xs text-muted">Labels are the word written next to the citation in the citing judgment (e.g. “followed”, “distinguished”); “What it says” shows that passage. An “overruled” counts only from a court and bench that can overrule the judgment.</p>
    </Card>
  );
}
