"use client";

import { CheckCircle2, CircleHelp, Copy, Plus, Scale, Sparkles, XCircle, AlertTriangle } from "lucide-react";
import { useState } from "react";
import { AiLabel, Alert, Badge, Button, Card, Label, Select } from "@/components/ui";
import { api } from "@/lib/api";

type Status = "risk" | "missing" | "check" | "ok";
interface Finding { id: string; status: Status; title: string; law: string; advice: string; excerpt?: string; fix_title?: string; fix?: string }
interface StampOption { key: string; article: string; text: string; duty?: number; when?: string }
interface Result {
  verdict: "risk" | "incomplete" | "check"; verdict_line: string; counts: Partial<Record<Status, number>>; findings: Finding[];
  blanks: number; blank_lines: string[]; verify: number; verify_lines: string[]; basics_missing: string[]; kind_label: string;
  stamp: { state: string; act: string; options: StampOption[] } | null;
}
interface FixOut { text: string; fixed: string[]; check: Result; ai_log_id: number; disclaimer: string }

const LOOK: Record<Status, { label: string; tone: "bad" | "warn" | "neutral" | "good"; icon: typeof XCircle }> = {
  risk: { label: "Risk", tone: "bad", icon: XCircle }, missing: { label: "Missing", tone: "warn", icon: AlertTriangle },
  check: { label: "Check", tone: "neutral", icon: CircleHelp }, ok: { label: "Present", tone: "good", icon: CheckCircle2 },
};
const VERDICT = { risk: "bad", incomplete: "warn", check: "good" } as const;

/** Put a clause, numbered after the last clause, before the Schedule or the signature block. */

// Agreements where no one is paid for goods or services, so the MSMED Act's 45 days do not arise.
const NO_MSME = ["agr_nda_mutual", "agr_nda_oneway", "agr_employment", "agr_leave_licence", "agr_ip_assignment", "agr_rent",
  "agr_poa_special", "agr_poa_general", "agr_mou", "agr_partnership", "agr_sale", "agr_gift", "agr_llp", "agr_settlement",
  "agr_loan", "agr_sha", "agr_csr", "agr_jv", "agr_development"];

export function insertClause(text: string, title: string, clause: string): string {
  const lines = text.split("\n");
  let at = lines.findIndex((l) => /^\s*(SCHEDULE|ANNEXURE)\b/.test(l) || /^\s*IN WITNESS WHEREOF/i.test(l));
  if (at < 0) at = lines.length;
  let n = 0;
  for (const l of lines.slice(0, at)) { const m = l.match(/^\s*(\d+)\.\s+\S/); if (m) n = Math.max(n, Number(m[1])); }
  const block = [`${n ? `${n + 1}. ` : ""}${title}`, clause, ""];
  while (at > 0 && lines[at - 1].trim() === "") at--;
  return [...lines.slice(0, at), "", ...block, ...lines.slice(at).filter((_, i) => i > 0 || lines[at].trim() !== "")].join("\n").replace(/\n{3,}/g, "\n\n");
}

/** Legality check of the drafted agreement: what is wrong or missing, suggested clauses, blanks and stamp duty. */
export function AgreementCheckCard({ template, draft, details, onDraft }: {
  template: string; draft: string; details: Record<string, string>; onDraft: (text: string, note?: string, aiLog?: number) => void;
}) {
  const [msme, setMsme] = useState("unknown");
  const [res, setRes] = useState<Result | null>(null);
  const [checkedText, setCheckedText] = useState("");
  const [busy, setBusy] = useState<"" | "check" | "fix">("");
  const [err, setErr] = useState<string | null>(null);
  const [done, setDone] = useState<string[]>([]);
  const [showOk, setShowOk] = useState(false);

  async function run(text = draft) {
    setBusy("check"); setErr(null);
    try {
      setRes(await api<Result>("/api/drafting/agreement-check", { method: "POST", json: { template, text, details, msme } }));
      setCheckedText(text); setDone([]);
    } catch (e) { setErr((e as Error).message); }
    setBusy("");
  }
  async function fixAll() {
    if (!confirm("The AI will revise the draft to fix the risks and missing clauses. Your current text will be replaced. Continue?")) return;
    setBusy("fix"); setErr(null);
    try {
      const r = await api<FixOut>("/api/drafting/agreement-fix", { method: "POST", json: { template, text: draft, details, msme } });
      onDraft(r.text, r.disclaimer, r.ai_log_id); setRes(r.check); setCheckedText(r.text); setDone(r.fixed);
    } catch (e) { setErr((e as Error).message); }
    setBusy("");
  }
  function insert(f: Finding) {
    if (!f.fix || !f.fix_title) return;
    onDraft(insertClause(draft, f.fix_title, f.fix)); setDone((d) => [...d, f.title]);
  }

  const stale = !!res && checkedText !== draft;
  const open = res?.findings.filter((f) => f.status === "risk" || f.status === "missing") ?? [];
  const checks = res?.findings.filter((f) => f.status === "check") ?? [];
  const ok = res?.findings.filter((f) => f.status === "ok") ?? [];

  const item = (f: Finding) => {
    const L = LOOK[f.status]; const Icon = L.icon; const fixed = done.includes(f.title);
    return (
      <li key={f.id} className="space-y-1.5 px-5 py-3 text-sm">
        <div className="flex flex-wrap items-center gap-2"><Icon className="h-4 w-4 text-muted" /><Badge tone={L.tone}>{L.label}</Badge>
          <span className="font-medium text-ink">{f.title}</span>{f.law && <span className="text-xs text-muted">{f.law}</span>}</div>
        <p className="text-ink-2">{f.advice}</p>
        {f.excerpt && <p className="border-l-2 border-line pl-2 text-xs italic text-muted">&ldquo;{f.excerpt}&rdquo;</p>}
        {f.fix && (
          <details className="rounded-lg border border-line p-2.5 text-xs" open={f.status === "risk"}>
            <summary className="cursor-pointer font-medium text-ink">Suggested clause: {f.fix_title}</summary>
            <p className="mt-1.5 whitespace-pre-wrap text-ink-2">{f.fix}</p>
            <div className="mt-2 flex flex-wrap gap-2">
              <Button variant="secondary" onClick={() => insert(f)} disabled={fixed}><Plus className="h-4 w-4" />{fixed ? "Inserted" : "Insert in the draft"}</Button>
              <Button variant="ghost" onClick={() => navigator.clipboard.writeText(f.fix ?? "")}><Copy className="h-4 w-4" />Copy</Button>
            </div>
            {f.status === "risk" && <p className="mt-1.5 text-muted">Then delete or change the flagged text above in the draft.</p>}
          </details>
        )}
      </li>
    );
  };

  return (
    <Card title={<span className="flex items-center gap-2"><Scale className="h-4 w-4 text-muted" />Legality check</span>}
      actions={<Button variant="secondary" onClick={() => run()} disabled={!!busy}>{busy === "check" ? "Checking…" : res ? "Check again" : "Check legality (free)"}</Button>}
      pad={false}>
      <div className="space-y-3 px-5 py-4 text-sm">
        <p className="text-xs text-muted">Checks the draft against Indian law (Contract Act ss. 27, 28, 56, 74; Arbitration Act s. 12(5); Copyright Act s. 19; Competition Act s. 3; labour codes; DPDP Act; stamp duty) and the sector rules of the industry chosen. No AI, no charge.</p>
        {!NO_MSME.includes(template) && (
          <div className="max-w-xs"><Label>Is the party being paid a micro or small enterprise (MSMED Act)?</Label>
            <Select value={msme} onChange={(e) => setMsme(e.target.value)}><option value="unknown">Not known</option><option value="yes">Yes</option><option value="no">No</option></Select></div>
        )}
        {err && <Alert tone="bad">{err}</Alert>}
        {stale && <Alert tone="warn">The draft has changed since this check. Check again to see the current position.</Alert>}
        {res && (
          <>
            <Alert tone={VERDICT[res.verdict]}>{res.verdict_line}</Alert>
            <div className="flex flex-wrap gap-2">
              <Badge tone="bad">{res.counts.risk ?? 0} risk</Badge><Badge tone="warn">{res.counts.missing ?? 0} missing</Badge>
              <Badge>{res.counts.check ?? 0} to check</Badge><Badge tone="good">{res.counts.ok ?? 0} present</Badge>
              <Badge tone={res.blanks ? "warn" : "good"}>{res.blanks} blanks</Badge>{res.verify > 0 && <Badge tone="warn">{res.verify} [VERIFY]</Badge>}
            </div>
            {res.basics_missing.length > 0 && <p className="text-xs text-warn-ink">Basic details not given: {res.basics_missing.join(", ")}. Fill them in the form on the left and load the draft again, or write them into the draft.</p>}
            {open.length > 0 && (
              <div className="flex flex-wrap items-center gap-2">
                <Button onClick={fixAll} disabled={!!busy}><Sparkles className="h-4 w-4" />{busy === "fix" ? "Fixing…" : `Fix ${open.length} with AI`}</Button>
                <span className="flex items-center gap-1 text-xs text-muted"><AiLabel /> revises only the clauses listed below; read every change.</span>
              </div>
            )}
            {done.length > 0 && <p className="text-xs text-good-ink">Fixed: {done.join("; ")}.</p>}
          </>
        )}
      </div>
      {res && (
        <>
          {open.length > 0 && <ul className="divide-y divide-line border-t border-line">{open.map(item)}</ul>}
          {checks.length > 0 && <><div className="border-t border-line px-5 pt-3 text-xs font-medium text-ink">Confirm before signing</div><ul className="divide-y divide-line">{checks.map(item)}</ul></>}
          {res.blanks > 0 && (
            <div className="border-t border-line px-5 py-3 text-xs">
              <div className="font-medium text-ink">Still to fill ({res.blanks})</div>
              <ul className="mt-1 list-disc space-y-0.5 pl-4 text-muted">{res.blank_lines.map((l, i) => <li key={i}>{l}</li>)}</ul>
            </div>
          )}
          {res.stamp && (
            <div className="border-t border-line px-5 py-3 text-xs text-ink-2">
              <span className="font-medium text-ink">Stamp duty ({res.stamp.state}):</span> {res.stamp.act}.
              {res.stamp.options.length > 0 ? <> Likely: {res.stamp.options.map((o) => o.article + (o.duty ? ` (Rs ${o.duty})` : "")).join(" or ")}; work it out in the Stamp duty card.</> : " Check the State's current Schedule before signing."}
            </div>
          )}
          {ok.length > 0 && (
            <div className="border-t border-line px-5 py-3 text-xs">
              <button type="button" className="font-medium text-brand hover:underline dark:text-accent" onClick={() => setShowOk(!showOk)}>{showOk ? "Hide" : "Show"} the {ok.length} points found in order</button>
              {showOk && <ul className="mt-1 list-disc space-y-0.5 pl-4 text-muted">{ok.map((f) => <li key={f.id}>{f.title}{f.law ? ` (${f.law})` : ""}</li>)}</ul>}
            </div>
          )}
        </>
      )}
    </Card>
  );
}
