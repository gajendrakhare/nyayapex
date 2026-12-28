"use client";

import { AlertTriangle, CheckCircle2, CircleHelp, ClipboardList, Copy, Download, FileCheck2, FileUp, XCircle } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ReportAI } from "@/components/ReportAI";
import { AiLabel, Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select, Textarea } from "@/components/ui";
import { api, upload, type Doc } from "@/lib/api";

type Status = "risk" | "missing" | "check" | "ok";
interface Finding { id: string; title: string; law: string; status: Status; advice: string; excerpt: string; page: number | null }
interface Result {
  kind: string; kind_label: string; guessed: string; findings: Finding[]; counts: Record<Status, number>;
  source: string; pages: number | null; characters: number;
  ai_review?: string; ai_log_id?: number; disclaimer?: string; truncated?: boolean; industry_label?: string;
}
type Source = "upload" | "document" | "paste";

const STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
  "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
  "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands",
  "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"];

const LOOK: Record<Status, { label: string; tone: "bad" | "warn" | "neutral" | "good"; icon: typeof XCircle; cls: string }> = {
  risk: { label: "Risk", tone: "bad", icon: XCircle, cls: "text-bad-ink" },
  missing: { label: "Missing", tone: "warn", icon: AlertTriangle, cls: "text-warn-ink" },
  check: { label: "Check", tone: "neutral", icon: CircleHelp, cls: "text-ink-2" },
  ok: { label: "Present", tone: "good", icon: CheckCircle2, cls: "text-good-ink" },
};

export default function AgreementReviewPage() {
  const [kinds, setKinds] = useState<{ key: string; label: string }[]>([]);
  const [industries, setIndustries] = useState<{ key: string; label: string }[]>([]);
  const [docs, setDocs] = useState<Doc[]>([]);
  const [source, setSource] = useState<Source>("upload");
  const [docId, setDocId] = useState("");
  const [text, setText] = useState("");
  const [uploading, setUploading] = useState<string | null>(null);
  const [form, setForm] = useState({ kind: "", client_side: "", state: "", industry: "", msme: "unknown", concerns: "" });
  const [busy, setBusy] = useState<"" | "check" | "ai">("");
  const [error, setError] = useState<string | null>(null);
  const [res, setRes] = useState<Result | null>(null);
  const [showOk, setShowOk] = useState(false);

  const loadDocs = () => api<Doc[]>("/api/documents").then((d) => setDocs(d.filter((x) => x.status === "done"))).catch(() => {});
  useEffect(() => {
    api<{ key: string; label: string }[]>("/api/drafting/agreement-review/kinds").then(setKinds).catch((e) => setError(e.message));
    api<{ key: string; label: string }[]>("/api/drafting/industries").then(setIndustries).catch(() => {});
    loadDocs();
  }, []);

  async function uploadFile(f: File) {
    setError(null); setUploading(`Uploading ${f.name}…`);
    try {
      const fd = new FormData(); fd.append("file", f); fd.append("use_ai", "false");
      const d = await upload<Doc>("/api/documents", fd);
      setUploading(`Reading ${f.name}…`);
      for (let i = 0; i < 120; i++) {  // text extraction only (no AI): usually a few seconds, a scanned file longer
        const x = await api<Doc>(`/api/documents/${d.id}`);
        if (x.status === "done") { await loadDocs(); setDocId(String(d.id)); setSource("document"); setUploading(null); return; }
        if (x.status === "failed") throw new Error(`Could not read ${f.name}. Try a text PDF or Word file, or paste the text.`);
        await new Promise((r) => setTimeout(r, 2000));
      }
      throw new Error("Reading the file is taking long. It will appear under 'Uploaded documents' when ready.");
    } catch (e) { setError((e as Error).message); }
    setUploading(null);
  }

  async function run(ai: boolean) {
    setBusy(ai ? "ai" : "check"); setError(null);
    try {
      setRes(await api<Result>("/api/drafting/agreement-review", {
        method: "POST",
        json: { ...form, ai, document_id: source === "document" && docId ? Number(docId) : null, text: source === "paste" ? text : "" },
      }));
    } catch (e) { setError((e as Error).message); }
    setBusy("");
  }

  const ready = (source === "document" && !!docId) || (source === "paste" && text.trim().length >= 200);
  const shown = res ? res.findings.filter((f) => showOk || f.status !== "ok") : [];
  const reportText = () => !res ? "" : [
    `AGREEMENT REVIEW - ${res.kind_label}`, `Source: ${res.source}`, form.client_side ? `For: ${form.client_side}` : "", "",
    "CHECKLIST",
    ...res.findings.map((f) => `[${LOOK[f.status].label}] ${f.title}${f.law ? ` (${f.law})` : ""}${f.page ? ` - p. ${f.page}` : ""}\n  ${f.advice}${f.excerpt ? `\n  Text: "${f.excerpt}"` : ""}`),
    ...(res.ai_review ? ["", "AI REVIEW", res.ai_review, "", res.disclaimer ?? ""] : []),
  ].filter((l) => l !== null).join("\n");
  function download() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([reportText()], { type: "text/plain;charset=utf-8" }));
    a.download = `Agreement review - ${res?.source ?? "agreement"}.txt`; a.click(); URL.revokeObjectURL(a.href);
  }

  return (
    <>
      <PageHeader title="Agreement Review" subtitle="Check an agreement against Indian law: a free checklist with the section and page for every point, and an AI review clause by clause from your client's side." />
      <div className="grid gap-6 xl:grid-cols-[26rem_1fr]">
        <div className="space-y-6">
          <Card title="1. The agreement">
            <div className="space-y-3">
              <div className="grid grid-cols-3 gap-1 rounded-lg border border-line p-1">
                {([["upload", "Upload"], ["document", "Uploaded documents"], ["paste", "Paste text"]] as const).map(([k, l]) => (
                  <button key={k} type="button" onClick={() => setSource(k)}
                    className={`rounded-md px-2 py-1.5 text-xs font-medium ${source === k ? "bg-brand text-white" : "text-ink-2 hover:bg-surface-2"}`}>{l}</button>
                ))}
              </div>
              {source === "upload" && (
                <label className="flex cursor-pointer flex-col items-center gap-2 rounded-xl border border-dashed border-line px-4 py-6 text-center text-sm text-ink-2 hover:bg-surface-2">
                  <FileUp className="h-6 w-6 text-muted" />
                  {uploading ?? "Choose a PDF or Word file"}
                  <span className="text-xs text-muted">The text is read without AI and kept in your Documents.</span>
                  <input type="file" className="hidden" accept=".pdf,.doc,.docx,.txt" disabled={!!uploading}
                    onChange={(e) => { const f = e.target.files?.[0]; if (f) uploadFile(f); e.target.value = ""; }} />
                </label>
              )}
              {source === "document" && (
                <div>
                  <Select value={docId} onChange={(e) => setDocId(e.target.value)}>
                    <option value="">— choose —</option>
                    {docs.map((d) => <option key={d.id} value={d.id}>{d.filename}</option>)}
                  </Select>
                  <p className="mt-1 text-xs text-muted">Files read in <Link href="/documents" className="underline">Document Intelligence</Link>.</p>
                </div>
              )}
              {source === "paste" && (
                <Textarea value={text} onChange={(e) => setText(e.target.value)} className="min-h-48 font-mono text-xs" placeholder="Paste the whole agreement here" />
              )}
            </div>
          </Card>

          <Card title="2. About the review">
            <div className="space-y-3">
              <div>
                <Label>Kind of agreement</Label>
                <Select value={form.kind} onChange={(e) => setForm({ ...form, kind: e.target.value })}>
                  <option value="">Find from the text</option>
                  {kinds.map((k) => <option key={k.key} value={k.key}>{k.label}</option>)}
                </Select>
              </div>
              <div><Label hint="your client">Reviewing for</Label>
                <Input value={form.client_side} onChange={(e) => setForm({ ...form, client_side: e.target.value })} placeholder="e.g. the Distributor, ABC Traders" /></div>
              <div><Label hint="stamp duty and registration">State where signed</Label>
                <Input list="ar-states" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} placeholder="e.g. Maharashtra" />
                <datalist id="ar-states">{STATES.map((s) => <option key={s} value={s} />)}</datalist></div>
              <div><Label>Industry / sector</Label>
                <Input list="ar-industries" value={form.industry} onChange={(e) => setForm({ ...form, industry: e.target.value })} placeholder="choose from the list, or type" />
                <datalist id="ar-industries">{industries.map((i) => <option key={i.key} value={i.label} />)}</datalist>
                <p className="mt-1 text-xs text-muted">A listed industry adds its own checks (licences, recall, audit rights and the like).</p></div>
              <div><Label hint="MSMED Act">Is the party being paid a micro or small enterprise?</Label>
                <Select value={form.msme} onChange={(e) => setForm({ ...form, msme: e.target.value })}>
                  <option value="unknown">Not known</option><option value="yes">Yes (Udyam registered)</option><option value="no">No</option>
                </Select></div>
              <div><Label hint="optional">Client&apos;s concerns</Label>
                <Textarea value={form.concerns} onChange={(e) => setForm({ ...form, concerns: e.target.value })} className="min-h-20"
                  placeholder="e.g. wants to exit early, worried about liability cap and payment delays" /></div>
              {error && <Alert tone="bad">{error}</Alert>}
              <Button variant="secondary" className="w-full" disabled={!ready || !!busy} loading={busy === "check"} onClick={() => run(false)}>
                <ClipboardList className="h-4 w-4" />Run checklist (free, no AI)</Button>
              <Button className="w-full" disabled={!ready || !!busy} loading={busy === "ai"} onClick={() => run(true)}>
                <FileCheck2 className="h-4 w-4" />Full review with AI</Button>
              {busy === "ai" && <p className="text-center text-xs text-muted">Reading the whole agreement with the smart model — this can take a minute or two.</p>}
            </div>
          </Card>
        </div>

        <div className="space-y-6">
          {!res ? (
            <Card><Empty icon={FileCheck2} title="No review yet">Upload or choose the agreement, tell us whose side you are on, and run the free checklist. The full review adds a summary of the key terms, clause-by-clause risks, what is missing and the changes to ask for.</Empty></Card>
          ) : (
            <>
              <Card title={<span className="flex items-center gap-2"><ClipboardList className="h-4 w-4 text-muted" />Checklist</span>}
                actions={<div className="flex gap-1">
                  <Button variant="ghost" title="Copy" onClick={() => navigator.clipboard.writeText(reportText())}><Copy className="h-4 w-4" /></Button>
                  <Button variant="ghost" title="Download" onClick={download}><Download className="h-4 w-4" /></Button>
                </div>}>
                <div className="flex flex-wrap items-center gap-2 text-sm">
                  <span className="text-ink">{res.kind_label}</span><span className="text-xs text-muted">· {res.source}{res.pages ? ` · ${res.pages} pages` : ""}</span>
                  {res.industry_label && <Badge tone="brand">{res.industry_label} checks</Badge>}
                  {!form.kind && res.guessed === "other" && <span className="text-xs text-warn-ink">Kind not recognised: choose it for the specific checks.</span>}
                </div>
                <div className="mt-3 flex flex-wrap gap-2">
                  {(["risk", "missing", "check", "ok"] as Status[]).map((s) => <Badge key={s} tone={LOOK[s].tone}>{res.counts[s] ?? 0} {LOOK[s].label.toLowerCase()}</Badge>)}
                </div>
                <ul className="mt-4 divide-y divide-line">
                  {shown.map((f) => {
                    const L = LOOK[f.status];
                    return (
                      <li key={f.id} className="py-3">
                        <div className="flex flex-wrap items-center gap-2">
                          <L.icon className={`h-4 w-4 shrink-0 ${L.cls}`} />
                          <span className="font-medium text-ink">{f.title}</span><Badge tone={L.tone}>{L.label}</Badge>
                          {f.page && <span className="text-xs text-muted">page {f.page}</span>}
                        </div>
                        {f.law && <div className="mt-1 pl-6 text-xs font-medium text-brand dark:text-accent">{f.law}</div>}
                        <p className="mt-1 pl-6 text-sm text-ink-2">{f.advice}</p>
                        {f.excerpt && <blockquote className="mt-1.5 ml-6 border-l-2 border-line pl-3 text-xs italic text-muted">“{f.excerpt}”</blockquote>}
                      </li>
                    );
                  })}
                </ul>
                {res.counts.ok > 0 && <button type="button" className="mt-2 text-xs font-medium text-brand underline-offset-2 hover:underline" onClick={() => setShowOk(!showOk)}>
                  {showOk ? "Hide" : "Show"} the {res.counts.ok} clauses found in order</button>}
                <p className="mt-3 text-[11px] text-muted">The checklist looks for words, not meaning: a point marked present may still be badly drafted, and a risk may be explained elsewhere. Read the clause before advising.</p>
              </Card>
              {res.ai_review ? (
                <Card title={<span className="flex items-center gap-2">AI review <AiLabel /></span>}>
                  <Alert tone="warn">{res.disclaimer}</Alert>
                  {res.truncated && <Alert tone="warn">The agreement is very long: only the first part was sent for the AI review.</Alert>}
                  <div className="prose-draft mt-4 whitespace-pre-wrap rounded-lg border border-line bg-surface p-5 text-sm text-ink">{res.ai_review}</div>
                  <div className="mt-3"><ReportAI feature="agreement_review" excerpt={res.ai_review.slice(0, 4000)} logId={res.ai_log_id ?? null} /></div>
                </Card>
              ) : (
                <Card><div className="flex flex-wrap items-center justify-between gap-3 text-sm text-ink-2">
                  <span>Want the key terms, clause-by-clause risks and the changes to ask for?</span>
                  <Button onClick={() => run(true)} loading={busy === "ai"} disabled={!!busy}><FileCheck2 className="h-4 w-4" />Full review with AI</Button>
                </div></Card>
              )}
            </>
          )}
        </div>
      </div>
    </>
  );
}
