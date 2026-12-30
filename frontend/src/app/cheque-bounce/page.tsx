"use client";

import { CalendarCheck, CircleAlert, CircleCheck, Clock, FileText, Landmark } from "lucide-react";
import { useEffect, useState } from "react";
import { Alert, Badge, Button, Card, Input, Label, PageHeader, Select, Textarea, fmtDate } from "@/components/ui";
import { api, type Case } from "@/lib/api";

type Step = { key: string; title: string; last_date: string; basis: string; note: string; earliest?: string;
  state: "open" | "done" | "late" | "overdue" | "elapsed"; days_left?: number; late_days?: number };
type Kit = { steps: Step[]; warnings: string[]; blockers: string[]; court: string; facts: string; notes: string[] };

const DATES: [string, string, string?][] = [
  ["cheque_date", "Date on the cheque"], ["presented_on", "Presented to the bank on"], ["returned_on", "Returned unpaid on (memo date)"],
  ["info_received_on", "Payee told of the dishonour on", "if later than the memo"], ["notice_sent_on", "Demand notice sent on"],
  ["notice_received_on", "Notice received by the drawer on", "or refused / returned unclaimed"], ["complaint_filed_on", "Complaint filed on", "if filed"],
];
const REASONS: [string, string][] = [["", "Choose…"], ["insufficient", "Funds insufficient"], ["exceeds", "Exceeds arrangement"], ["closed", "Account closed"],
  ["stop", "Payment stopped by drawer"], ["signature", "Signature differs / incomplete"], ["other", "Other reason"]];

const DRAFTS: [string, string][] = [["ni138_demand_notice", "Draft the demand notice"], ["ni_138", "Draft the complaint (s.138 / s.142)"]];

function StateBadge({ s }: { s: Step }) {
  if (s.state === "elapsed") return <Badge>15 days over</Badge>;
  if (s.state === "done") return <Badge tone="good"><CircleCheck className="h-3 w-3" />done in time</Badge>;
  if (s.state === "late") return <Badge tone="bad"><CircleAlert className="h-3 w-3" />{s.late_days} day(s) late</Badge>;
  if (s.state === "overdue") return <Badge tone="bad"><CircleAlert className="h-3 w-3" />time passed</Badge>;
  return <Badge tone={(s.days_left ?? 99) <= 5 ? "warn" : "brand"}><Clock className="h-3 w-3" />{s.days_left} day(s) left</Badge>;
}

export default function ChequeBouncePage() {
  const [f, setF] = useState<Record<string, string>>({ reason: "", notice_mode: "Registered Post A.D. / Speed Post" });
  const [paid, setPaid] = useState(false);
  const [kit, setKit] = useState<Kit | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cases, setCases] = useState<Case[]>([]);
  const [caseId, setCaseId] = useState("");
  const [saved, setSaved] = useState<string | null>(null);

  useEffect(() => { api<Case[]>("/api/cases").then(setCases).catch(() => {}); }, []);
  const set = (k: string, v: string) => { setF((x) => ({ ...x, [k]: v })); setKit(null); setSaved(null); };

  async function run() {
    setError(null); setBusy(true);
    const body: Record<string, unknown> = { paid_within_15: paid };
    for (const [k, v] of Object.entries(f)) if (v.trim()) body[k] = k === "amount" ? Number(v.replace(/,/g, "")) : v.trim();
    try { setKit(await api<Kit>("/api/compliance/cheque-bounce", { method: "POST", json: body })); }
    catch (e) { setError(e instanceof Error ? e.message : "Could not work out the dates."); }
    finally { setBusy(false); }
  }

  function draft(format: string) {
    if (!kit) return;
    sessionStorage.setItem("nyay.draftFacts", kit.facts);
    const q = new URLSearchParams({ format, forum: "DISTRICT", facts: "handover", ...(caseId ? { case: caseId } : {}) });
    window.open(`/drafting?${q}`, "_blank");
  }

  async function save() {
    if (!kit || !caseId) return;
    setError(null);
    try {
      const open = kit.steps.filter((s) => s.state === "open" && s.key !== "payment");
      for (const s of open) {
        await api(`/api/matters/${caseId}/tasks`, { method: "POST", json: {
          title: `Cheque bounce: ${s.title.toLowerCase()} (last date ${fmtDate(s.last_date)})`, details: `${s.basis}. ${s.note}`, due_date: s.last_date } });
      }
      setSaved(open.length ? `${open.length} deadline(s) added to the matter's tasks.` : "Nothing open to add.");
    } catch (e) { setError(e instanceof Error ? e.message : "Could not save to the matter."); }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-5">
      <PageHeader title="Cheque bounce kit (s.138 NI Act)"
        subtitle="Enter the dates you have: every deadline from presentation to the complaint, what is still open, and the notice and complaint drafts with the facts filled in." />

      <Card title="1. The cheque and the dates">
        <div className="grid gap-3 sm:grid-cols-3">
          <div><Label>Cheque number</Label><Input value={f.cheque_no ?? ""} onChange={(e) => set("cheque_no", e.target.value)} /></div>
          <div><Label>Amount (Rs)</Label><Input inputMode="decimal" value={f.amount ?? ""} onChange={(e) => set("amount", e.target.value)} /></div>
          <div><Label>Return reason</Label><Select value={f.reason} onChange={(e) => set("reason", e.target.value)}>{REASONS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</Select></div>
          {DATES.map(([k, l, hint]) => (
            <div key={k}><Label hint={hint}>{l}</Label><Input type="date" value={f[k] ?? ""} onChange={(e) => set(k, e.target.value)} /></div>
          ))}
          <label className="flex items-end gap-2 pb-2 text-sm text-ink"><input type="checkbox" className="accent-[var(--brand)]" checked={paid} onChange={(e) => { setPaid(e.target.checked); setKit(null); }} />Drawer paid within 15 days</label>
        </div>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <div><Label>Payee / complainant</Label><Input value={f.payee ?? ""} onChange={(e) => set("payee", e.target.value)} /></div>
          <div><Label>Drawer / accused</Label><Input value={f.drawer ?? ""} onChange={(e) => set("drawer", e.target.value)} placeholder="If a company or firm, its name" /></div>
          <div><Label>Drawn on (bank, branch)</Label><Input value={f.bank ?? ""} onChange={(e) => set("bank", e.target.value)} /></div>
          <div><Label hint="decides the court, s.142(2)">Deposited through (payee&apos;s bank, branch)</Label><Input value={f.payee_bank ?? ""} onChange={(e) => set("payee_bank", e.target.value)} /></div>
          <div className="sm:col-span-2"><Label>The debt or liability</Label><Textarea className="min-h-16" value={f.debt ?? ""} onChange={(e) => set("debt", e.target.value)} placeholder="e.g. friendly loan of Rs 2,50,000 given on 01.06.2026 by bank transfer, repayable by 31.08.2026" /></div>
          <div><Label>Notice sent by</Label><Input value={f.notice_mode ?? ""} onChange={(e) => set("notice_mode", e.target.value)} /></div>
        </div>
        <div className="mt-4 flex justify-end"><Button onClick={run} loading={busy}><CalendarCheck className="h-4 w-4" />Work out the dates</Button></div>
      </Card>

      {error && <Alert tone="bad">{error}</Alert>}

      {kit && (
        <>
          {kit.blockers.map((b, i) => <Alert key={i} tone="bad">{b}</Alert>)}
          {kit.warnings.map((w, i) => <Alert key={i} tone="warn">{w}</Alert>)}
          <Card title="2. Timeline">
            {kit.steps.length === 0 ? <p className="text-sm text-muted">Enter at least the date on the cheque or the return date.</p> : (
              <ol className="space-y-3">
                {kit.steps.map((s) => (
                  <li key={s.key} className="flex flex-col gap-1 rounded-lg border border-line p-3 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <p className="text-sm font-medium text-ink">{s.title}</p>
                      <p className="text-xs text-ink-2">{s.basis}</p>
                      <p className="mt-1 text-xs text-muted">{s.note}</p>
                    </div>
                    <div className="flex shrink-0 flex-col items-start gap-1 sm:items-end">
                      <span className="text-sm font-semibold text-ink">{s.earliest ? `${fmtDate(s.earliest)} – ` : "by "}{fmtDate(s.last_date)}</span>
                      <StateBadge s={s} />
                    </div>
                  </li>
                ))}
              </ol>
            )}
            <p className="mt-3 text-xs text-muted">If a last date falls on a court holiday, filing on the next working day is in time. Holidays are not built in.</p>
          </Card>

          <Card title="3. Drafts and the matter">
            <div className="flex flex-wrap gap-2">
              {DRAFTS.map(([k, l]) => <Button key={k} variant="secondary" onClick={() => draft(k)}><FileText className="h-4 w-4" />{l}</Button>)}
            </div>
            <p className="mt-2 text-xs text-muted">Opens the Drafting Assistant with these facts filled in; load the standard format or generate the draft there.</p>
            <div className="mt-4 flex flex-wrap items-end gap-2">
              <div className="min-w-64 flex-1"><Label>Add the open deadlines to a matter&apos;s tasks</Label>
                <Select value={caseId} onChange={(e) => { setCaseId(e.target.value); setSaved(null); }}>
                  <option value="">Choose a matter…</option>
                  {cases.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
                </Select>
              </div>
              <Button variant="secondary" disabled={!caseId} onClick={save}>Add to tasks</Button>
            </div>
            {saved && <p className="mt-2 text-sm text-good-ink">{saved}</p>}
            <details className="mt-4"><summary className="cursor-pointer text-xs text-ink-2">Facts passed to the drafts</summary>
              <pre className="mt-2 whitespace-pre-wrap rounded-md bg-surface-2 p-3 text-xs text-ink">{kit.facts}</pre></details>
          </Card>

          <Card title={<span className="flex items-center gap-2"><Landmark className="h-4 w-4" />Where to file and what else to know</span>}>
            <p className="text-sm text-ink">{kit.court}</p>
            <ul className="mt-3 ml-5 list-disc space-y-1 text-sm text-ink-2">{kit.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
          </Card>
        </>
      )}
    </div>
  );
}
