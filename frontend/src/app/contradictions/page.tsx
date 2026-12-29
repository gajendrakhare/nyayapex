"use client";

import { ArrowDown, ArrowUp, CheckCircle2, Download, FileDown, Plus, Scale, Trash2, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { AiLabel, Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select } from "@/components/ui";
import { api, postDownload, type Doc } from "@/lib/api";

const ROLES: [string, string][] = [
  ["fir", "FIR / first information"], ["police", "Statement to police (s.180 BNSS / s.161 CrPC)"],
  ["magistrate", "Statement before Magistrate (s.183 BNSS / s.164 CrPC)"], ["chief", "Deposition: examination-in-chief"],
  ["cross", "Deposition: cross-examination"], ["complaint", "Complaint"], ["chargesheet", "Charge-sheet / final report"],
  ["medical", "Medical / post-mortem report"], ["other", "Other document"],
];

type Pick = { id: number; role: string; pages: string };
type Statement = { doc: string; page: number; quote: string; verified: boolean };
type Item = { kind: string; topic: string; severity: string; point: string; statements: Statement[]; absent_in: string[];
  absent_wrong?: string[]; why_it_matters: string; questions: string[]; verified: boolean };
type Result = { summary: string; items: Item[]; consistent: string[]; witness: string; ai_log_id: number; unverified: number;
  documents: { key: string; filename: string; label: string; pages: number[] }[] };

export default function ContradictionsPage() {
  const [docs, setDocs] = useState<Doc[]>([]);
  const [picks, setPicks] = useState<Pick[]>([]);
  const [add, setAdd] = useState("");
  const [witness, setWitness] = useState("");
  const [focus, setFocus] = useState("");
  const [title, setTitle] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [res, setRes] = useState<Result | null>(null);

  useEffect(() => { api<Doc[]>("/api/documents").then((d) => setDocs(d.filter((x) => x.status === "done"))).catch((e) => setError(e.message)); }, []);

  const name = (id: number) => docs.find((d) => d.id === id)?.filename ?? `Document ${id}`;
  const move = (i: number, by: number) => setPicks((p) => {
    const q = [...p]; const [x] = q.splice(i, 1); q.splice(i + by, 0, x); return q;
  });
  const set = (i: number, v: Partial<Pick>) => setPicks((p) => p.map((x, j) => (j === i ? { ...x, ...v } : x)));

  async function run() {
    setError(null); setRes(null); setBusy(true);
    try {
      setRes(await api<Result>("/api/documents/contradictions", { method: "POST", json: { docs: picks, witness, focus, deep: true } }));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not compare the statements.");
    } finally {
      setBusy(false);
    }
  }

  async function download(fmt: "docx" | "pdf") {
    if (!res) return;
    try {
      await postDownload("/api/documents/contradictions/export", { result: res, title, fmt }, `Contradictions and omissions.${fmt}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not make the file.");
    }
  }

  const label = (k: string) => res?.documents.find((d) => d.key === k)?.label ?? k;

  return (
    <div className="mx-auto max-w-5xl space-y-5">
      <PageHeader title="Contradictions & omissions"
        subtitle="Compare a witness's FIR, police statement, statement before the Magistrate and deposition: every difference with the exact words and page, and questions for cross-examination." />

      <Card title="1. The statements, in the order they were made">
        {docs.length === 0 ? (
          <p className="text-sm text-muted">No documents yet. Upload the FIR, statements and deposition in <Link className="text-brand underline" href="/documents">Document Intelligence</Link> first (scanned copies are read with OCR).</p>
        ) : (
          <>
            <div className="flex gap-2">
              <Select value={add} onChange={(e) => setAdd(e.target.value)}>
                <option value="">Choose a document…</option>
                {docs.filter((d) => !picks.some((p) => p.id === d.id)).map((d) => <option key={d.id} value={d.id}>{d.filename} ({d.pages} pages)</option>)}
              </Select>
              <Button variant="secondary" disabled={!add || picks.length >= 8} onClick={() => { setPicks([...picks, { id: Number(add), role: picks.length ? "chief" : "fir", pages: "" }]); setAdd(""); }}>
                <Plus className="h-4 w-4" />Add
              </Button>
            </div>
            <div className="mt-4 space-y-2">
              {picks.map((p, i) => (
                <div key={p.id} className="grid items-end gap-2 rounded-lg border border-line p-3 sm:grid-cols-[auto_1fr_1fr_8rem_auto]">
                  <span className="text-sm font-semibold text-ink">D{i + 1}</span>
                  <div className="min-w-0"><Label>Document</Label><p className="truncate text-sm text-ink">{name(p.id)}</p></div>
                  <div><Label>What it is</Label>
                    <Select value={p.role} onChange={(e) => set(i, { role: e.target.value })}>{ROLES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</Select>
                  </div>
                  <div><Label hint="blank = all">Pages</Label><Input value={p.pages} onChange={(e) => set(i, { pages: e.target.value })} placeholder="e.g. 3-5" /></div>
                  <div className="flex">
                    <Button variant="ghost" disabled={i === 0} onClick={() => move(i, -1)} title="Earlier"><ArrowUp className="h-4 w-4" /></Button>
                    <Button variant="ghost" disabled={i === picks.length - 1} onClick={() => move(i, 1)} title="Later"><ArrowDown className="h-4 w-4" /></Button>
                    <Button variant="danger" onClick={() => setPicks(picks.filter((_, j) => j !== i))} title="Remove"><Trash2 className="h-4 w-4" /></Button>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <div><Label hint="leave blank to compare all witnesses">Witness</Label><Input value={witness} onChange={(e) => setWitness(e.target.value)} placeholder="e.g. PW-1 Suresh (complainant)" /></div>
          <div><Label hint="optional">Look especially at</Label><Input value={focus} onChange={(e) => setFocus(e.target.value)} placeholder="e.g. time of the incident, who was present" /></div>
        </div>
        <div className="mt-4 flex justify-end">
          <Button onClick={run} loading={busy} disabled={picks.length < 2}><Scale className="h-4 w-4" />Compare statements</Button>
        </div>
        {busy && <p className="mt-2 text-right text-xs text-muted">Reading every page and checking each quote against the record… this can take a minute or two.</p>}
      </Card>

      {error && <Alert tone="bad">{error}</Alert>}

      {res && (
        <Card title={<span className="flex items-center gap-2">Result <AiLabel /></span>} actions={
          <div className="flex gap-2">
            <Button variant="ghost" onClick={() => download("docx")}><Download className="h-4 w-4" />Word</Button>
            <Button variant="ghost" onClick={() => download("pdf")}><FileDown className="h-4 w-4" />PDF</Button>
          </div>}>
          <div className="mb-4"><Label hint="printed at the top of the note">Case title</Label><Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="State v. Ram Kumar, S.T. No. 5 of 2026" /></div>
          {res.summary && <p className="mb-4 text-sm text-ink">{res.summary}</p>}
          {res.unverified > 0 && <Alert tone="warn">{res.unverified} point(s) could not be matched word for word to the record. They are shown last and marked; check them against the certified copy before use.</Alert>}
          {res.items.length === 0 ? <Empty icon={CheckCircle2} title="No material contradiction or omission found" /> : (
            <ol className="mt-3 space-y-4">
              {res.items.map((it, i) => (
                <li key={i} className="rounded-lg border border-line p-4">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-semibold text-ink">{i + 1}. {it.point}</span>
                    <Badge tone={it.kind === "contradiction" ? "bad" : it.kind === "omission" ? "warn" : "neutral"}>{it.kind}</Badge>
                    <Badge tone={it.severity === "major" ? "bad" : "neutral"}>{it.severity}</Badge>
                    <Badge>{it.topic}</Badge>
                    {it.verified ? <Badge tone="good">quotes found in the record</Badge> : <Badge tone="warn">check</Badge>}
                  </div>
                  <div className="mt-3 space-y-2">
                    {it.statements.map((s, j) => (
                      <div key={j} className="rounded-md bg-surface-2 p-2 text-sm">
                        <p className="text-xs text-muted">{s.doc} · {label(s.doc)} · page {s.page}
                          {!s.verified && <span className="ml-2 inline-flex items-center gap-1 text-warn-ink"><TriangleAlert className="h-3 w-3" />not found in the record</span>}</p>
                        <p className="text-ink">&ldquo;{s.quote}&rdquo;</p>
                      </div>
                    ))}
                    {it.absent_in.length > 0 && <p className="text-xs text-ink-2">Not stated in: {it.absent_in.map((k) => `${k} (${label(k)})`).join(", ")}</p>}
                    {it.absent_wrong && <p className="text-xs text-warn-ink">Check: the same words do appear in {it.absent_wrong.join(", ")}.</p>}
                    {it.why_it_matters && <p className="text-sm text-ink-2">{it.why_it_matters}</p>}
                    {it.questions.length > 0 && (
                      <div><p className="text-xs font-medium text-ink-2">Questions for cross-examination</p>
                        <ol className="ml-5 list-[lower-alpha] text-sm text-ink">{it.questions.map((q, k) => <li key={k}>{q}</li>)}</ol>
                      </div>
                    )}
                  </div>
                </li>
              ))}
            </ol>
          )}
          {res.consistent.length > 0 && (
            <div className="mt-4"><p className="text-xs font-medium text-ink-2">Where the statements agree</p>
              <ul className="ml-5 list-disc text-sm text-ink">{res.consistent.map((c, i) => <li key={i}>{c}</li>)}</ul></div>
          )}
          <p className="mt-4 text-xs text-muted">
            AI register #{res.ai_log_id}. A witness&apos;s attention must be drawn to the part of the earlier written statement before it is used to contradict him (s.148 BSA);
            a statement to the police may be used only for that purpose (s.181(1) BNSS), and an omission may amount to a contradiction if significant in its context (s.181, Explanation).
          </p>
        </Card>
      )}
    </div>
  );
}
