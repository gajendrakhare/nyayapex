"use client";

import clsx from "clsx";
import { Calculator, CalendarClock, FileCheck2, UploadCloud } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select, StatusBadge, fmtDate } from "@/components/ui";
import { api, upload, type Case, type Defect, type FilingStatus } from "@/lib/api";

interface Report {
  status: FilingStatus; pages: number; body_font_size: number; body_font: string;
  annexures_found: string[]; defects: Defect[]; note: string;
}
interface LimitType { id: string; group?: string; label: string; period: string; basis?: string; start: string; copy: boolean }
interface LimitRes {
  label: string; basis: string; last_date: string | null; status: string; steps: string[]; warnings: string[];
  days_left?: number; delay_days?: number; condonation: { possible: boolean | null; text: string; outer_date?: string } | null;
}

export default function CompliancePage() {
  const [cases, setCases] = useState<Case[]>([]);
  useEffect(() => { api<Case[]>("/api/cases").then(setCases).catch(() => {}); }, []);

  return (
    <>
      <PageHeader title="Registry Compliance" subtitle="Know your filing status before you reach the registry counter. Rule-based — zero AI tokens." />
      <div className="grid gap-6 xl:grid-cols-2">
        <FormatCheck cases={cases} />
        <LimitationCalc cases={cases} />
      </div>
      <div className="mt-6"><CourtFeeCalc /></div>
    </>
  );
}

function FormatCheck({ cases }: { cases: Case[] }) {
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [caseId, setCaseId] = useState("");
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    if (!file) return;
    setLoading(true); setError(null);
    const form = new FormData();
    form.append("file", file);
    if (caseId) form.append("case_id", caseId);
    try { setReport(await upload<Report>("/api/compliance/check", form)); } catch (e) { setError((e as Error).message); }
    setLoading(false);
  }

  return (
    <div className="space-y-6">
      <Card title="Paper-book format check">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <button onClick={() => input.current?.click()}
            className="flex flex-1 items-center gap-3 rounded-lg border-2 border-dashed border-line px-4 py-3 text-left hover:border-brand/50">
            <UploadCloud className="h-5 w-5 text-muted" />
            <span className="truncate text-sm text-ink">{file?.name ?? "Choose final PDF…"}</span>
            <input ref={input} type="file" accept=".pdf" hidden onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          </button>
          <div className="sm:w-44">
            <Label>Update matter</Label>
            <Select value={caseId} onChange={(e) => setCaseId(e.target.value)}>
              <option value="">— none —</option>
              {cases.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
            </Select>
          </div>
          <Button onClick={run} loading={loading} disabled={!file}>Check</Button>
        </div>
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
      </Card>

      {report ? (
        <Card pad={false}>
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line px-5 py-4">
            <div>
              <div className="text-xs font-medium uppercase tracking-wide text-ink-2">Filing readiness status</div>
              <div className="mt-1.5"><StatusBadge status={report.status} large /></div>
            </div>
            <div className="grid grid-cols-3 gap-4 text-right text-sm">
              <div><div className="text-xs text-muted">Pages</div><div className="font-medium tabular-nums text-ink">{report.pages}</div></div>
              <div><div className="text-xs text-muted">Body font</div><div className="font-medium tabular-nums text-ink">{report.body_font_size} pt</div></div>
              <div><div className="text-xs text-muted">Annexures</div><div className="font-medium tabular-nums text-ink">{report.annexures_found.length}</div></div>
            </div>
          </div>
          {report.defects.length ? (
            <ul className="divide-y divide-line">
              {report.defects.map((d) => (
                <li key={d.code} className="flex gap-3 px-5 py-3.5">
                  <Badge tone={d.severity === "critical" ? "bad" : d.severity === "major" ? "warn" : "neutral"}>{d.severity}</Badge>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-ink">{d.issue}</p>
                    <p className="mt-0.5 text-sm text-ink-2">Fix: {d.fix}</p>
                    {d.pages.length > 0 && <p className="mt-0.5 text-xs text-muted">Pages: {d.pages.join(", ")}</p>}
                  </div>
                </li>
              ))}
            </ul>
          ) : <div className="p-5"><Alert tone="good">No defects found by the automated check.</Alert></div>}
          <p className="border-t border-line px-5 py-3 text-xs text-muted">{report.note}</p>
        </Card>
      ) : <Card><Empty icon={FileCheck2} title="Upload the final paper-book">Checks A4 size, font, margins, pagination, index, synopsis, prayer, affidavit and annexure marking.</Empty></Card>}
    </div>
  );
}

function LimitationCalc({ cases }: { cases: Case[] }) {
  const [types, setTypes] = useState<LimitType[]>([]);
  const [articles, setArticles] = useState<LimitType[] | null>(null);
  const [mode, setMode] = useState<"common" | "schedule">("common");
  const [q, setQ] = useState("");
  const [f, setF] = useState({ kind: "slp_judgment", order_date: "", copy_applied: "", copy_ready: "", filing_date: "", case_id: "" });
  const [res, setRes] = useState<LimitRes | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => { api<LimitType[]>("/api/compliance/limitation/types").then(setTypes).catch(() => {}); }, []);

  function pickSchedule() {
    setMode("schedule"); setRes(null);
    if (!articles) api<LimitType[]>("/api/compliance/limitation/articles").then((a) => { setArticles(a); if (a[0]) setF((x) => ({ ...x, kind: a[0].id })); }).catch((e) => setError(e.message));
    else if (articles[0]) setF((x) => ({ ...x, kind: articles[0].id }));
  }
  function pickCommon() { setMode("common"); setRes(null); setF((x) => ({ ...x, kind: types[0]?.id ?? "slp_judgment" })); }

  const groups = [...new Set(types.map((t) => t.group))];
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const shownArticles = (articles ?? []).filter((a) => words.every((w) => a.label.toLowerCase().includes(w)));
  const chosen = (mode === "common" ? types : articles ?? []).find((t) => t.id === f.kind);

  async function calc() {
    setError(null);
    const body = Object.fromEntries(Object.entries(f).filter(([, v]) => v !== ""));
    try { setRes(await api<LimitRes>("/api/compliance/limitation", { method: "POST", json: { ...body, case_id: f.case_id ? Number(f.case_id) : undefined } })); }
    catch (e) { setError((e as Error).message); }
  }

  const barred = res?.status === "TIME-BARRED" || res?.status === "BEYOND CONDONABLE LIMIT";
  const c = res?.condonation;
  return (
    <div className="space-y-6">
      <Card title="Limitation calculator">
        <div className="mb-3 inline-flex rounded-lg border border-line p-0.5 text-sm" role="tablist">
          <button role="tab" aria-selected={mode === "common"} onClick={pickCommon} className={clsx("rounded-md px-3 py-1", mode === "common" ? "bg-surface-2 font-medium text-ink" : "text-ink-2")}>Courts &amp; tribunals</button>
          <button role="tab" aria-selected={mode === "schedule"} onClick={pickSchedule} className={clsx("rounded-md px-3 py-1", mode === "schedule" ? "bg-surface-2 font-medium text-ink" : "text-ink-2")}>Any Article of the Schedule</button>
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="sm:col-span-2">
            <Label>Proceeding</Label>
            {mode === "common" ? (
              <Select value={f.kind} onChange={(e) => { setF({ ...f, kind: e.target.value }); setRes(null); }}>
                {groups.map((g) => (
                  <optgroup key={g} label={g}>
                    {types.filter((t) => t.group === g).map((t) => <option key={t.id} value={t.id}>{t.label} — {t.period}</option>)}
                  </optgroup>
                ))}
              </Select>
            ) : (
              <>
                <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search: specific performance, 116, ex parte, execution…" className="mb-2" />
                <Select value={f.kind} onChange={(e) => { setF({ ...f, kind: e.target.value }); setRes(null); }} size={6}>
                  {articles === null && <option>Loading the Schedule…</option>}
                  {shownArticles.map((a) => <option key={a.id} value={a.id}>{a.label} — {a.period}</option>)}
                </Select>
              </>
            )}
            {chosen && <p className="mt-1.5 text-xs text-muted">{chosen.period}{chosen.basis ? ` · ${chosen.basis}` : ""}</p>}
          </div>
          <div>
            <Label>{chosen?.start ? "Date the period runs from" : "Date of judgment / order"}</Label>
            <Input type="date" value={f.order_date} onChange={(e) => setF({ ...f, order_date: e.target.value })} />
            {chosen?.start && <p className="mt-1 text-xs text-muted">{chosen.start}</p>}
          </div>
          <div><Label hint="default today">Intended filing date</Label><Input type="date" value={f.filing_date} onChange={(e) => setF({ ...f, filing_date: e.target.value })} /></div>
          {(chosen?.copy ?? true) && (
            <>
              <div><Label hint="optional">Certified copy applied</Label><Input type="date" value={f.copy_applied} onChange={(e) => setF({ ...f, copy_applied: e.target.value })} /></div>
              <div><Label hint="optional">Certified copy ready</Label><Input type="date" value={f.copy_ready} onChange={(e) => setF({ ...f, copy_ready: e.target.value })} /></div>
            </>
          )}
          <div className="sm:col-span-2">
            <Label hint="saves expiry date">Matter</Label>
            <Select value={f.case_id} onChange={(e) => setF({ ...f, case_id: e.target.value })}>
              <option value="">— none —</option>
              {cases.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
            </Select>
          </div>
        </div>
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
        <Button className="mt-4 w-full" onClick={calc} disabled={!f.order_date || !chosen}><CalendarClock className="h-4 w-4" />Calculate</Button>
      </Card>

      {res && (
        <Card>
          <div className={clsx("rounded-lg border-2 p-4", barred ? "border-bad/60" : "border-good/50")}>
            <div className="text-xs font-medium uppercase tracking-wide text-ink-2">{res.label}</div>
            <div className="mt-1 text-2xl font-semibold text-ink">{res.last_date ? fmtDate(res.last_date) : "No fixed period"}</div>
            <div className={clsx("mt-1 text-sm font-medium", barred ? "text-bad-ink" : "text-good-ink")}>
              {res.status}{res.days_left != null && ` · ${res.days_left} day(s) left`}{res.delay_days != null && ` · delay of ${res.delay_days} day(s)`}
            </div>
          </div>
          {c && <div className="mt-3"><Alert tone={c.possible === false ? "bad" : "warn"}>{c.text}{c.possible && " Use the Drafting Assistant to prepare the application."}</Alert></div>}
          <h3 className="mb-2 mt-4 text-xs font-semibold uppercase tracking-wide text-ink-2">Working</h3>
          <ol className="list-decimal space-y-1 pl-5 text-sm text-ink">{res.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          <p className="mt-3 text-xs text-muted">Basis: {res.basis}</p>
          {res.warnings.map((w, i) => <div key={i} className="mt-2"><Alert tone="warn">{w}</Alert></div>)}
        </Card>
      )}
    </div>
  );
}

interface FeeType { id: string; group: string; label: string; basis: string; input: string; verified: boolean }
interface FeeRes { label: string; group: string; fee: number; basis: string; steps: string[]; verified: boolean; warnings: string[] }

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

/** Tribunal and special-forum fees, each with the rule it comes from. */
function CourtFeeCalc() {
  const [types, setTypes] = useState<FeeType[]>([]);
  const [kind, setKind] = useState("");
  const [amount, setAmount] = useState("");
  const [res, setRes] = useState<FeeRes | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<FeeType[]>("/api/compliance/court-fee/types").then((t) => { setTypes(t); if (t[0]) setKind(t[0].id); }).catch((e) => setError(e.message));
  }, []);

  const groups = [...new Set(types.map((t) => t.group))];
  const chosen = types.find((t) => t.id === kind);

  async function calc() {
    setError(null);
    try { setRes(await api<FeeRes>("/api/compliance/court-fee", { method: "POST", json: { kind, amount: chosen?.input ? Number(amount) : undefined } })); }
    catch (e) { setError((e as Error).message); setRes(null); }
  }

  return (
    <div className="grid gap-6 xl:grid-cols-2">
      <Card title="Court fee calculator">
        <div className="space-y-3">
          <div>
            <Label>Proceeding</Label>
            <Select value={kind} onChange={(e) => { setKind(e.target.value); setRes(null); }}>
              {groups.map((g) => (
                <optgroup key={g} label={g}>
                  {types.filter((t) => t.group === g).map((t) => <option key={t.id} value={t.id}>{t.label}{t.verified ? "" : " (check)"}</option>)}
                </optgroup>
              ))}
            </Select>
            {chosen && <p className="mt-1.5 text-xs text-muted">{chosen.basis}</p>}
          </div>
          {chosen?.input && (
            <div>
              <Label>{chosen.input}</Label>
              <Input type="number" min={0} inputMode="numeric" value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="e.g. 2500000" />
              {amount && Number(amount) > 0 && <p className="mt-1 text-xs text-muted">{inr(Number(amount))}</p>}
            </div>
          )}
        </div>
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
        <Button className="mt-4 w-full" onClick={calc} disabled={!chosen || (!!chosen.input && amount === "")}><Calculator className="h-4 w-4" />Calculate fee</Button>
        <p className="mt-3 text-xs text-muted">State court fees: Gujarat, Maharashtra and Haryana (ad valorem scale). Other States are not covered yet.</p>
      </Card>

      {res && (
        <Card>
          <div className="rounded-lg border-2 border-line p-4">
            <div className="flex items-center justify-between gap-2">
              <div className="text-xs font-medium uppercase tracking-wide text-ink-2">{res.label}</div>
              {res.verified ? <Badge tone="good">from the official text</Badge> : <Badge tone="warn">check before filing</Badge>}
            </div>
            <div className="mt-1 text-2xl font-semibold text-ink">{inr(res.fee)}</div>
          </div>
          <h3 className="mb-2 mt-4 text-xs font-semibold uppercase tracking-wide text-ink-2">Working</h3>
          <ol className="list-decimal space-y-1 pl-5 text-sm text-ink">{res.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          <p className="mt-3 text-xs text-muted">Basis: {res.basis}</p>
          {res.warnings.map((w, i) => <div key={i} className="mt-2"><Alert tone="warn">{w}</Alert></div>)}
        </Card>
      )}
    </div>
  );
}
