"use client";

import { ExternalLink, Layers, Scale } from "lucide-react";
import { useState } from "react";
import { Alert, Badge, Button, Card, Empty, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

interface CourtCard { id: number; title: string; date: string | null; citation: string | null; forum: string; bench: number | null; source_url: string | null }
interface Treatment { treatment: string; label: string; by: CourtCard; page: number; para: number | null; cited_paras: string | null; quote: string; rule: string | null }
interface Proposition { n: number; proposition: string; quote: string; page: number; status: string; treatments: Treatment[] }
interface Report {
  judgment: CourtCard; propositions: Proposition[]; general: Treatment[]; general_status: string | null;
  citing_total: number; citing_read: number; mentions_read: number; unverified_dropped: number;
  hierarchy_note: string; note: string; ai_log_id: number;
}

type Tone = "good" | "bad" | "warn" | "neutral";
const STATUS_TONE: Record<string, Tone> = {
  "Overruled": "bad", "Overruling indicated - verify": "warn", "Doubted / referred": "warn",
  "Followed": "good", "Distinguished only": "neutral", "No later treatment in library": "neutral",
};
const TREAT_TONE: Record<string, Tone> = {
  overruled: "bad", overruled_unconfirmed: "warn", noted_overruled: "warn", disapproved: "warn", doubted: "warn", referred: "warn", not_followed: "warn",
  followed: "good", applied: "good", approved: "good", explained: "neutral", distinguished: "neutral", mentioned: "neutral",
};

const year = (d: string | null) => (d ? d.slice(0, 4) : "");
const benchLine = (c: CourtCard) => [c.forum, c.bench ? `${c.bench}-judge bench` : "bench not read", year(c.date)].filter(Boolean).join(" · ");

function TreatmentRow({ t }: { t: Treatment }) {
  return (
    <li className="py-3">
      <div className="flex flex-wrap items-center gap-2">
        <Badge tone={TREAT_TONE[t.treatment] ?? "neutral"}>{t.label}</Badge>
        <span className="text-sm font-medium text-ink">{t.by.title}</span>
        {t.by.citation && <span className="font-mono text-xs text-muted">{t.by.citation}</span>}
      </div>
      <div className="mt-1 text-xs text-muted">
        {benchLine(t.by)} · p.{t.page}{t.para ? ` · para ${t.para}` : ""}{t.cited_paras ? ` · refers to para ${t.cited_paras}` : ""}
        {t.by.source_url && <a href={t.by.source_url} target="_blank" rel="noreferrer" className="ml-2 inline-flex items-center gap-0.5 text-brand hover:underline dark:text-accent">open<ExternalLink className="h-3 w-3" /></a>}
      </div>
      {t.quote && <blockquote className="mt-1.5 border-l-2 border-line pl-3 text-sm text-ink-2">“{t.quote}”</blockquote>}
      {t.rule && <p className="mt-1 text-xs text-warn-ink">{t.rule}</p>}
    </li>
  );
}

/** Proposition-level citator: no single good/bad-law label - each holding has its own later treatment. */
export function Citator({ docId }: { docId: number }) {
  const [rep, setRep] = useState<Report | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [shownFor, setShownFor] = useState(docId);
  if (shownFor !== docId) { setShownFor(docId); setRep(null); setError(null); }

  async function run() {
    setLoading(true); setError(null);
    try { setRep(await api<Report>(`/api/research/judgments/${docId}/citator`)); }
    catch (e) { setError((e as Error).message); }
    setLoading(false);
  }

  if (!rep) {
    return (
      <Card>
        <div className="flex flex-wrap items-center gap-3">
          <Layers className="h-6 w-6 text-muted" />
          <div className="min-w-0 flex-1">
            <div className="font-medium text-ink">Proposition-level check</div>
            <p className="text-sm text-muted">Each legal proposition of this judgment, and how later judgments in the library treated it, with quotes, page, paragraph and bench strength. Takes about a minute (AI-assisted).</p>
          </div>
          <Button onClick={run} loading={loading}>Check each proposition</Button>
        </div>
        {loading && <Spinner label="Reading the judgment and the later judgments that cite it…" />}
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      <Card>
        <div className="text-xs uppercase tracking-wide text-muted">Proposition-level check</div>
        <div className="mt-1 font-medium text-ink">{rep.judgment.title}</div>
        <div className="text-sm text-muted">{rep.judgment.citation ? `${rep.judgment.citation} · ` : ""}{benchLine(rep.judgment)}</div>
        <div className="mt-2 text-xs text-muted">
          {rep.citing_total} later library judgment(s) cite it · {rep.citing_read} read{rep.citing_total > rep.citing_read ? " (Supreme Court and newest first)" : ""}
          {rep.unverified_dropped > 0 && ` · ${rep.unverified_dropped} reading(s) left out because the quote could not be checked`}
        </div>
      </Card>

      {rep.propositions.length ? rep.propositions.map((p) => (
        <Card key={p.n}>
          <div className="flex flex-wrap items-start gap-3">
            <span className="mt-0.5 rounded-md bg-surface-2 px-2 py-0.5 font-mono text-xs text-ink-2">P{p.n}</span>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="font-medium text-ink">{p.proposition}</span>
                <Badge tone={STATUS_TONE[p.status] ?? "neutral"}>{p.status}</Badge>
              </div>
              <blockquote className="mt-1.5 border-l-2 border-line pl-3 text-sm text-ink-2">“{p.quote}” <span className="text-xs text-muted">p.{p.page}</span></blockquote>
            </div>
          </div>
          {p.treatments.length > 0 && <ul className="mt-2 divide-y divide-line">{p.treatments.map((t, i) => <TreatmentRow key={i} t={t} />)}</ul>}
        </Card>
      )) : <Empty icon={Scale} title="No proposition could be quoted from this judgment's text" />}

      {rep.general.length > 0 && (
        <Card title="Cited for the judgment generally (no single proposition)">
          <ul className="divide-y divide-line">{rep.general.map((t, i) => <TreatmentRow key={i} t={t} />)}</ul>
        </Card>
      )}

      <p className="text-xs text-muted">{rep.hierarchy_note}</p>
      <p className="text-xs text-muted">{rep.note} · AI register #{rep.ai_log_id}</p>
    </div>
  );
}
