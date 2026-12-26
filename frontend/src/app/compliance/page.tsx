"use client";

import clsx from "clsx";
import { Calculator, CalendarClock, FileCheck2, UploadCloud } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select, StatusBadge, fmtDate } from "@/components/ui";
import { api, upload, type Case, type Defect, type FilingStatus } from "@/lib/api";
import { CASE_TYPES, COURT_LEVELS, HIGH_COURTS, STATES, TRIBUNALS, courtLine, levelOf, matterState, tribunalOf, type CourtLevel } from "@/lib/courts";
import { useQueryParam } from "@/lib/hooks";

interface Report {
  status: FilingStatus; pages: number; body_font_size: number; body_font: string;
  annexures_found: string[]; defects: Defect[]; note: string; court_level?: string; checked_as?: string;
  court_rule?: { key: string; rule: string; source: string; url: string } | null;
}
/** A court whose own paper-book format rule is held, read from its official text. */
interface CourtRule {
  key: string; high_court: string | null; issuer: string; tribunal?: string | null; match?: string | null; unless?: string | null;
  states: string[]; rule: string; source: string; url: string;
}

/** The held rule for a High Court, a tribunal (`hc` is then the tribunal's name), or a State's district courts. */
function ruleFor(rules: CourtRule[], level: string, hc?: string | null, state?: string | null) {
  const norm = (v: string) => v.toLowerCase().replace(/\band\b/g, "&");
  if (level === "HC" && hc) return rules.find((r) => r.high_court && norm(hc).includes(norm(r.high_court.replace("High Court of ", ""))));
  if (level === "TRIBUNAL" && hc) {
    // "unless" keeps an appellate tribunal ("NCLAT", "DRAT") from reading as the tribunal below it
    return rules.find((r) => r.match && new RegExp(r.match, "i").test(hc) && !(r.unless && new RegExp(r.unless, "i").test(hc)));
  }
  if (level === "DISTRICT" && state) return rules.find((r) => r.states.includes(state));
  return undefined;
}
/** A provision in the Bare Acts library: opens /law?code=…&s=… */
interface LawRef { code: string; s: string }
/** A format in the Drafting Assistant that goes with a calculator entry. */
interface DraftRef { id: string; court: string; tribunal?: string | null; label: string }
interface LimitType {
  id: string; group?: string; label: string; period: string; basis?: string; start: string; copy: boolean;
  court?: string; tribunal?: string | null; ref?: LawRef | null; drafts?: DraftRef[];
}

/** Where a proceeding is filed: the calculators pick this first, then show only its proceedings. */
const LIMIT_FORUMS: [string, string][] = [["DISTRICT", "District courts"], ["TRIBUNAL", "Tribunals"], ["HC", "High Court"],
  ["SC", "Supreme Court"], ["ADR", "Arbitration & mediation"]];

function ForumTabs({ forums, value, onPick }: { forums: [string, string][]; value: string; onPick: (v: string) => void }) {
  return (
    <div className="flex flex-wrap gap-1.5" role="tablist" aria-label="Court or tribunal">
      {forums.map(([v, label]) => (
        <button key={v} type="button" role="tab" aria-selected={value === v} onClick={() => onPick(v)}
          className={clsx("rounded-lg border px-3 py-1.5 text-sm", value === v ? "border-brand bg-brand/10 font-medium text-ink" : "border-line text-ink-2 hover:border-brand/50")}>
          {label}
        </button>
      ))}
    </div>
  );
}

function LawLink({ r }: { r?: LawRef | null }) {
  if (!r) return null;
  const name = r.s.startsWith("ART") ? `Art. ${r.s.slice(3)}` : `s. ${r.s}`;
  return (
    <a href={`/law?code=${encodeURIComponent(r.code)}&s=${encodeURIComponent(r.s)}`} target="_blank" rel="noopener noreferrer"
      className="font-medium text-brand underline-offset-2 hover:underline">Read {name} in Bare Acts ↗</a>
  );
}

function draftHref(d: { id: string; court: string; tribunal?: string | null }, caseId?: string) {
  const q = new URLSearchParams({ format: d.id, forum: d.court });
  if (d.tribunal) q.set("tribunal", d.tribunal);
  if (caseId) q.set("case", caseId);
  return `/drafting?${q}`;
}

function DraftLinks({ drafts, caseId }: { drafts?: DraftRef[]; caseId?: string }) {
  if (!drafts?.length) return null;
  return (
    <p className="mt-1.5 text-xs text-muted">
      Draft it:{" "}
      {drafts.map((d, i) => (
        <span key={`${d.id}-${d.court}`}>{i > 0 && " · "}
          <Link href={draftHref(d, caseId)} className="font-medium text-brand underline-offset-2 hover:underline">{d.label}</Link>
        </span>
      ))}
    </p>
  );
}

/** The calculator entry named in the address (?limit=… or ?fee=…), when the page is opened from a draft. */
function wanted(param: string) {
  return typeof window === "undefined" ? null : new URLSearchParams(window.location.search).get(param);
}

/** Where a matter is filed, in the calculators' terms: a district court, High Court, Supreme Court or a tribunal. */
function matterForum(c: Case, tribunals: string[]) {
  const level = levelOf(c);
  const court = level === "OTHER" ? "DISTRICT" : level;
  return { court, tribunal: court === "TRIBUNAL" ? tribunalOf(c.court_name, tribunals) ?? "" : "" };
}

/** Cases, fetched only when the page is opened for one matter (?case=…) and the list is needed at once. */
function casesIfAsked(): Promise<Case[]> {
  return wanted("case") ? api<Case[]>("/api/cases").catch(() => []) : Promise.resolve([]);
}

/** Words typed in the search box, matched against the label, the tribunal and the basis. */
function matches(words: string[], ...fields: (string | null | undefined)[]) {
  const text = fields.filter(Boolean).join(" ").toLowerCase();
  return words.every((w) => text.includes(w));
}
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
      <div id="court-fee" className="mt-6 scroll-mt-20"><CourtFeeCalc cases={cases} /></div>
      <div id="pre-deposit" className="mt-6 scroll-mt-20"><PreDepositCalc /></div>
    </>
  );
}

interface CheckItem {
  text: string; basis: string; kind: "law" | "judgment" | "practice"; ref: LawRef | null; draft: DraftRef | null;
  calc: "fee" | "limitation" | "predeposit" | null; when: string | null;
}
interface Checklist { specific: boolean; items: CheckItem[]; note: string }

/** What to file with the matter, by court and case type. Ticks are for the advocate's own use and are not saved. */
function FilingChecklist({ caseId, level, caseType }: { caseId: string; level: string; caseType: string }) {
  const [data, setData] = useState<Checklist | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState<Record<number, boolean>>({});
  useEffect(() => {
    const q = new URLSearchParams(caseId ? { case_id: caseId } : { level, case_type: caseType });
    api<Checklist>(`/api/compliance/checklist?${q}`).then(setData).catch((e) => setError((e as Error).message));
  }, [caseId, level, caseType]);
  const calcHref = (k: string) => k === "fee" ? `/compliance${caseId ? `?case=${caseId}` : ""}#court-fee`
    : k === "predeposit" ? "/compliance#pre-deposit" : `/compliance${caseId ? `?case=${caseId}` : ""}`;
  const ticked = data ? data.items.filter((_, i) => done[i]).length : 0;
  return (
    <Card title={`What to file: ${caseType || "matter"}`} actions={data ? <span className="text-xs text-muted">{ticked}/{data.items.length} ready</span> : null}>
      {error && <Alert tone="bad">{error}</Alert>}
      {!data && !error && <p className="text-sm text-muted">Loading…</p>}
      {data && <>
        {!data.specific && <p className="mb-3 text-xs text-warn-ink">No list of its own for this case type yet: general items only.</p>}
        <ul className="space-y-2.5">
          {data.items.map((it, i) => (
            <li key={i} className="flex gap-2.5">
              <input type="checkbox" checked={!!done[i]} onChange={(e) => setDone({ ...done, [i]: e.target.checked })}
                className="mt-1 accent-[var(--brand)]" aria-label={it.text} />
              <div className="min-w-0 flex-1 text-sm">
                <p className={clsx("text-ink", done[i] && "text-muted line-through")}>{it.text}{it.when && <span className="text-muted"> (if {it.when})</span>}</p>
                <p className="mt-0.5 flex flex-wrap items-center gap-x-3 gap-y-0.5 text-xs text-ink-2">
                  <span>{it.basis}</span>
                  {it.kind === "practice" && <Badge tone="warn">practice: check your court&apos;s rules</Badge>}
                  {it.kind === "judgment" && <Badge tone="neutral">Supreme Court judgment</Badge>}
                  <LawLink r={it.ref} />
                  {it.draft && <Link href={draftHref(it.draft, caseId || undefined)} className="font-medium text-brand underline-offset-2 hover:underline">Draft: {it.draft.label}</Link>}
                  {it.calc && <Link href={calcHref(it.calc)} className="font-medium text-brand underline-offset-2 hover:underline">
                    {it.calc === "fee" ? "Court fee calculator" : it.calc === "predeposit" ? "Pre-deposit calculator" : "Limitation calculator"}</Link>}
                </p>
              </div>
            </li>
          ))}
        </ul>
        <p className="mt-3 border-t border-line pt-2 text-xs text-muted">{data.note}</p>
      </>}
    </Card>
  );
}

function FormatCheck({ cases }: { cases: Case[] }) {
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  // Opened from a matter (?case=…): that matter is chosen. Its court decides the rules; without a matter, the court picked here.
  const asked = useQueryParam("case");
  const [picked, setPicked] = useState<string | null>(null);
  const caseId = picked ?? (asked && cases.some((c) => String(c.id) === asked) ? asked : "");
  const matter = cases.find((c) => String(c.id) === caseId);
  const [court, setCourt] = useState("SC");
  const level = matter ? levelOf(matter) : court;
  // without a matter: which High Court, or which State's district courts
  const [hcPick, setHcPick] = useState("");
  const [statePick, setStatePick] = useState("");
  const [trPick, setTrPick] = useState("");
  const [rules, setRules] = useState<CourtRule[]>([]);
  useEffect(() => { api<CourtRule[]>("/api/compliance/court-rules").then(setRules).catch(() => setRules([])); }, []);
  const rule = matter ? ruleFor(rules, level, matter.court_name, matterState(matter)) : ruleFor(rules, level, level === "TRIBUNAL" ? trPick : hcPick, statePick);
  const [ctype, setCtype] = useState("");
  const typeList = CASE_TYPES[level as CourtLevel] ?? [];
  const caseType = matter ? matter.case_type : typeList.includes(ctype) ? ctype : typeList[0] ?? "";
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    if (!file) return;
    setLoading(true); setError(null);
    const form = new FormData();
    form.append("file", file);
    if (caseId) form.append("case_id", caseId);
    else {
      form.append("court_level", court);
      if (court === "HC" && hcPick) form.append("court_name", hcPick);
      if (court === "DISTRICT" && statePick) form.append("state", statePick);
      if (court === "TRIBUNAL" && trPick) form.append("court_name", trPick);
    }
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
          <Button onClick={run} loading={loading} disabled={!file}>Check</Button>
        </div>
        <div className={clsx("mt-3 grid gap-3", !matter && (court === "HC" || court === "DISTRICT" || court === "TRIBUNAL") ? "sm:grid-cols-2" : "sm:grid-cols-3")}>
          <div>
            <Label hint="its result is saved to the matter">Matter</Label>
            <Select value={caseId} onChange={(e) => setPicked(e.target.value)} aria-label="Matter">
              <option value="">— none —</option>
              {cases.map((c) => <option key={c.id} value={c.id}>{c.title} · {courtLine(c)}</option>)}
            </Select>
          </div>
          <div>
            <Label hint={matter ? "from the matter" : undefined}>Court rules</Label>
            <Select value={level} onChange={(e) => setCourt(e.target.value)} disabled={!!matter} aria-label="Court rules">
              {COURT_LEVELS.map((l) => <option key={l.key} value={l.key}>{l.label}</option>)}
            </Select>
          </div>
          {!matter && court === "HC" && (
            <div>
              <Label>High Court</Label>
              <Select value={hcPick} onChange={(e) => setHcPick(e.target.value)} aria-label="High Court">
                <option value="">— choose —</option>
                {HIGH_COURTS.map((h) => <option key={h} value={h}>{h.replace("High Court of ", "")}</option>)}
              </Select>
            </div>
          )}
          {!matter && court === "TRIBUNAL" && (
            <div>
              <Label>Tribunal</Label>
              <Select value={trPick} onChange={(e) => setTrPick(e.target.value)} aria-label="Tribunal">
                <option value="">— choose —</option>
                {TRIBUNALS.map((t) => <option key={t} value={t}>{t}</option>)}
              </Select>
            </div>
          )}
          {!matter && court === "DISTRICT" && (
            <div>
              <Label>State</Label>
              <Select value={statePick} onChange={(e) => setStatePick(e.target.value)} aria-label="State">
                <option value="">— choose —</option>
                {STATES.map((s) => <option key={s} value={s}>{s}</option>)}
              </Select>
            </div>
          )}
          <div>
            <Label hint={matter ? "from the matter" : undefined}>Case type</Label>
            <Select value={caseType} onChange={(e) => setCtype(e.target.value)} disabled={!!matter} aria-label="Case type">
              {(matter && !typeList.includes(caseType) ? [caseType, ...typeList] : typeList).map((t) => <option key={t} value={t}>{t}</option>)}
            </Select>
          </div>
        </div>
        {rule ? (
          <div className="mt-2 rounded-lg border border-line bg-surface-2 px-3 py-2 text-xs text-ink-2">
            <span className="font-medium text-ink">{level === "DISTRICT" ? `${rule.issuer} rule for district courts` : level === "TRIBUNAL" ? `${rule.issuer} Rules` : `${rule.issuer}'s own rule`}:</span>{" "}
            {rule.rule}{" "}
            <a href={rule.url} target="_blank" rel="noopener noreferrer" className="text-brand hover:underline">Source: {rule.source}</a>
          </div>
        ) : (
          <p className="mt-2 text-xs text-muted">{level === "SC"
            ? "Checked against Supreme Court e-filing practice: A4, Times New Roman 14, margins, index, synopsis, prayer, affidavit, Annexure P-1 …"
            : `General checks: A4, page numbers, blank pages and the prayer. Supreme Court practices (font, margins, synopsis, P-1 marking) are shown as guidance only.${
              rules.length ? ` Courts whose own rule is held: ${rules.map((r) => r.tribunal ?? (r.high_court ? r.high_court.replace("High Court of ", "") : `${r.states.join(", ")} district courts`)).join("; ")}.` : ""}`}</p>
        )}
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
      </Card>

      <FilingChecklist key={`${caseId}|${level}|${caseType}`} caseId={caseId} level={level} caseType={caseType} />

      {report ? (
        <Card pad={false}>
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line px-5 py-4">
            <div>
              <div className="text-xs font-medium uppercase tracking-wide text-ink-2">Filing readiness status{report.checked_as ? ` · ${report.checked_as}` : ""}</div>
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
          <p className="border-t border-line px-5 py-3 text-xs text-muted">{report.note}
            {report.court_rule && <> <a href={report.court_rule.url} target="_blank" rel="noopener noreferrer" className="text-brand hover:underline">Read the rule</a></>}</p>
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
  const [f, setF] = useState({ kind: "", order_date: "", copy_applied: "", copy_ready: "", filing_date: "", case_id: "" });
  const [court, setCourt] = useState("DISTRICT");
  const [tribunal, setTribunal] = useState("");
  const [find, setFind] = useState("");
  const [res, setRes] = useState<LimitRes | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [filled, setFilled] = useState("");

  useEffect(() => {
    Promise.all([api<LimitType[]>("/api/compliance/limitation/types"), casesIfAsked()]).then(([t, cs]) => {
      setTypes(t);
      const asked = t.find((x) => x.id === wanted("limit"));
      const first = asked ?? t.find((x) => x.court === "DISTRICT") ?? t[0];
      if (asked) { setCourt(asked.court ?? "DISTRICT"); setTribunal(asked.tribunal ?? ""); }
      if (first) setF((x) => ({ ...x, kind: first.id }));
      const c = cs.find((x) => String(x.id) === wanted("case"));
      if (c) applyMatter(c, t, asked ? asked.id : "");
    }).catch(() => {});
  // eslint-disable-next-line react-hooks/exhaustive-deps -- runs once, on load
  }, []);

  /** A matter is chosen: its forum, its tribunal and the decision date fill in; what the advocate picked stays if it fits. */
  function applyMatter(c: Case, t: LimitType[], kind: string) {
    const tribs = [...new Set(t.filter((x) => x.court === "TRIBUNAL" && x.tribunal).map((x) => x.tribunal as string))];
    const m = matterForum(c, tribs);
    const fits = (x: LimitType) => x.court === m.court && (m.court !== "TRIBUNAL" || !m.tribunal || x.tribunal === m.tribunal);
    const keep = t.find((x) => x.id === kind && fits(x));
    const next = keep ?? t.find(fits);
    const decided = c.details?.decision_date || "";
    setMode("common"); setFind(""); setRes(null);
    setCourt(m.court); setTribunal(next?.court === "TRIBUNAL" ? next.tribunal ?? "" : "");
    setF((x) => ({ ...x, case_id: String(c.id), kind: next?.id ?? x.kind, order_date: x.order_date || decided }));
    const forum = m.tribunal || LIMIT_FORUMS.find(([v]) => v === m.court)?.[1] || m.court;
    setFilled(`From the matter: ${forum}${m.court === "TRIBUNAL" && !m.tribunal ? " (pick the tribunal)" : ""}${decided && !f.order_date ? `, order date ${fmtDate(decided)} (decision date)` : ""}. Check the proceeding before you calculate.`);
  }
  function pickMatter(id: string) {
    const c = cases.find((x) => String(x.id) === id);
    if (c) applyMatter(c, types, f.kind);
    else { setF((x) => ({ ...x, case_id: "" })); setFilled(""); }
  }

  const tribunals = [...new Set(types.filter((t) => t.court === "TRIBUNAL" && t.tribunal).map((t) => t.tribunal as string))].sort();
  const inForum = (t: LimitType, c: string, tr: string) => t.court === c && (c !== "TRIBUNAL" || t.tribunal === tr);

  function pick(id: string) { setF((x) => ({ ...x, kind: id })); setRes(null); }
  function pickForum(c: string, tr = "") {
    const t = c === "TRIBUNAL" ? (tr || tribunal || tribunals[0] || "") : "";
    setCourt(c); setTribunal(t); setFind("");
    const first = types.find((x) => inForum(x, c, t));
    if (first) pick(first.id);
  }
  function pickFound(id: string) {  // a search result: show it in its own forum
    const t = types.find((x) => x.id === id);
    if (!t) return;
    setCourt(t.court ?? "DISTRICT"); setTribunal(t.tribunal ?? ""); setFind(""); pick(id);
  }
  function pickSchedule() {
    setMode("schedule"); setRes(null);
    if (!articles) api<LimitType[]>("/api/compliance/limitation/articles").then((a) => { setArticles(a); if (a[0]) setF((x) => ({ ...x, kind: a[0].id })); }).catch((e) => setError(e.message));
    else if (articles[0]) setF((x) => ({ ...x, kind: articles[0].id }));
  }
  function pickCommon() { setMode("common"); pickForum(court, tribunal); }

  const shown = types.filter((t) => inForum(t, court, tribunal));
  const groups = [...new Set(shown.map((t) => t.group))];
  const findWords = find.toLowerCase().split(/\s+/).filter(Boolean);
  const found = findWords.length ? types.filter((t) => matches(findWords, t.label, t.tribunal, t.basis, t.group)) : [];
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const shownArticles = (articles ?? []).filter((a) => words.every((w) => a.label.toLowerCase().includes(w)));
  const chosen = (mode === "common" ? types : articles ?? []).find((t) => t.id === f.kind);
  const forumName = (t: LimitType) => t.tribunal ?? LIMIT_FORUMS.find(([v]) => v === t.court)?.[1] ?? "";

  async function calc() {
    setError(null);
    const body = Object.fromEntries(Object.entries(f).filter(([, v]) => v !== ""));
    try { setRes(await api<LimitRes>("/api/compliance/limitation", { method: "POST", json: { ...body, case_id: f.case_id ? Number(f.case_id) : undefined } })); }
    catch (e) { setError((e as Error).message); }
  }

  const barred = res?.status === "TIME-BARRED" || res?.status === "BEYOND CONDONABLE LIMIT";
  const c = res?.condonation;
  // the condonation format is for district courts and High Courts; elsewhere the forum's own rules apply
  const condoneIn = chosen?.court === "HC" || chosen?.court === "DISTRICT" ? chosen.court : null;
  return (
    <div className="space-y-6">
      <Card title="Limitation calculator">
        <div className="mb-3">
          <Label hint="fills the forum and order date; saves the expiry date">Matter</Label>
          <Select value={f.case_id} onChange={(e) => pickMatter(e.target.value)}>
            <option value="">— none —</option>
            {cases.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
          </Select>
          {filled && f.case_id && <p className="mt-1.5 text-xs text-muted">{filled}</p>}
        </div>
        <div className="mb-3 inline-flex rounded-lg border border-line p-0.5 text-sm" role="tablist">
          <button role="tab" aria-selected={mode === "common"} onClick={pickCommon} className={clsx("rounded-md px-3 py-1", mode === "common" ? "bg-surface-2 font-medium text-ink" : "text-ink-2")}>Courts &amp; tribunals</button>
          <button role="tab" aria-selected={mode === "schedule"} onClick={pickSchedule} className={clsx("rounded-md px-3 py-1", mode === "schedule" ? "bg-surface-2 font-medium text-ink" : "text-ink-2")}>Any Article of the Schedule</button>
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="sm:col-span-2">
            {mode === "common" ? (
              <>
                <Input value={find} onChange={(e) => setFind(e.target.value)} placeholder="Search any court or tribunal: NCLAT, s. 37, cheque, ITAT…" className="mb-3" aria-label="Search proceedings" />
                {findWords.length > 0 ? (
                  found.length ? (
                    <ul className="max-h-64 divide-y divide-line overflow-y-auto rounded-lg border border-line">
                      {found.map((t) => (
                        <li key={t.id}>
                          <button type="button" onClick={() => pickFound(t.id)} className="w-full px-3 py-2 text-left hover:bg-surface-2">
                            <span className="text-sm text-ink">{t.label}</span>
                            <span className="block text-xs text-muted">{forumName(t)} · {t.period}</span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-sm text-muted">Nothing found. Try another word, or pick the court or tribunal below.</p>
                ) : (
                  <>
                    <Label>Court or tribunal</Label>
                    <ForumTabs forums={LIMIT_FORUMS} value={court} onPick={(c) => pickForum(c)} />
                    {court === "TRIBUNAL" && (
                      <div className="mt-3">
                        <Label>Tribunal / commission</Label>
                        <Select value={tribunal} onChange={(e) => pickForum("TRIBUNAL", e.target.value)}>
                          {tribunals.map((t) => <option key={t} value={t}>{t}</option>)}
                        </Select>
                      </div>
                    )}
                    <div className="mt-3">
                      <Label>Proceeding</Label>
                      <Select value={f.kind} onChange={(e) => pick(e.target.value)}>
                        {groups.length > 1 ? groups.map((g) => (
                          <optgroup key={g} label={g}>
                            {shown.filter((t) => t.group === g).map((t) => <option key={t.id} value={t.id}>{t.label} — {t.period}</option>)}
                          </optgroup>
                        )) : shown.map((t) => <option key={t.id} value={t.id}>{t.label} — {t.period}</option>)}
                      </Select>
                    </div>
                  </>
                )}
              </>
            ) : (
              <>
                <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search: specific performance, 116, ex parte, execution…" className="mb-2" />
                <Select value={f.kind} onChange={(e) => { setF({ ...f, kind: e.target.value }); setRes(null); }} size={6}>
                  {articles === null && <option>Loading the Schedule…</option>}
                  {shownArticles.map((a) => <option key={a.id} value={a.id}>{a.label} — {a.period}</option>)}
                </Select>
              </>
            )}
            {chosen && !findWords.length && (
              <>
                <p className="mt-1.5 text-xs text-muted">{chosen.period}{chosen.basis ? ` · ${chosen.basis}` : ""}{chosen.ref && <> · <LawLink r={chosen.ref} /></>}</p>
                <DraftLinks drafts={chosen.drafts} caseId={f.case_id} />
              </>
            )}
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
          {c && <div className="mt-3"><Alert tone={c.possible === false ? "bad" : "warn"}>{c.text}{c.possible && condoneIn && <> <Link href={draftHref({ id: "condonation_5", court: condoneIn }, f.case_id)} className="font-medium underline">Draft the condonation application</Link>.</>}{c.possible && !condoneIn && " Use the Drafting Assistant to prepare the application."}</Alert></div>}
          <h3 className="mb-2 mt-4 text-xs font-semibold uppercase tracking-wide text-ink-2">Working</h3>
          <ol className="list-decimal space-y-1 pl-5 text-sm text-ink">{res.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          <p className="mt-3 text-xs text-muted">Basis: {res.basis}{chosen?.ref && <> · <LawLink r={chosen.ref} /></>}</p>
          <DraftLinks drafts={chosen?.drafts} caseId={f.case_id} />
          {res.warnings.map((w, i) => <div key={i} className="mt-2"><Alert tone="warn">{w}</Alert></div>)}
        </Card>
      )}
    </div>
  );
}

interface FeeType {
  id: string; group: string; label: string; basis: string; input: string; verified: boolean;
  court?: string; tribunal?: string | null; state?: string | null; ref?: LawRef | null; drafts?: DraftRef[];
}
const FEE_FORUMS: [string, string][] = [["DISTRICT", "Civil courts (State court fees)"], ["TRIBUNAL", "Tribunals and commissions"]];
const FEE_STATE_KEY = "nyay.feeState";  // the State last picked, kept on this device
interface FeeRes { label: string; group: string; fee: number; basis: string; steps: string[]; verified: boolean; warnings: string[] }

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

/** Tribunal and special-forum fees, each with the rule it comes from. */
function CourtFeeCalc({ cases }: { cases: Case[] }) {
  const [types, setTypes] = useState<FeeType[]>([]);
  const [kind, setKind] = useState("");
  const [amount, setAmount] = useState("");
  const [res, setRes] = useState<FeeRes | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [court, setCourt] = useState("TRIBUNAL");
  const [place, setPlace] = useState("");  // the tribunal, or the State for State court fees
  const [find, setFind] = useState("");

  const [caseId, setCaseId] = useState("");
  const [filled, setFilled] = useState("");

  useEffect(() => {
    Promise.all([api<FeeType[]>("/api/compliance/court-fee/types"), casesIfAsked()]).then(([t, cs]) => {
      setTypes(t);
      const asked = t.find((x) => x.id === wanted("fee"));
      if (asked) setCourt(asked.court ?? "TRIBUNAL");
      const saved = localStorage.getItem(FEE_STATE_KEY) || "";
      const mine = asked ? undefined : t.find((x) => x.court === "DISTRICT" && x.state === saved);
      if (mine) setCourt("DISTRICT");
      const first = asked ?? mine ?? t.find((x) => x.court === "TRIBUNAL") ?? t[0];
      if (first) { setKind(first.id); setPlace(first.tribunal ?? first.state ?? ""); }
      const c = cs.find((x) => String(x.id) === wanted("case"));
      if (c && !asked) applyMatter(c, t);  // after the defaults, so the matter wins
    }).catch((e) => setError(e.message));
  }, []);

  /** A matter is chosen: its tribunal, or its State for State court fees, fills in. */
  function applyMatter(c: Case, t: FeeType[]) {
    setCaseId(String(c.id)); setFind(""); setRes(null);
    const tribs = [...new Set(t.filter((x) => x.court === "TRIBUNAL" && x.tribunal).map((x) => x.tribunal as string))];
    const m = matterForum(c, tribs);
    const state = matterState(c);
    const hit = m.court === "TRIBUNAL" ? t.find((x) => x.court === "TRIBUNAL" && x.tribunal === m.tribunal)
      : m.court === "DISTRICT" || m.court === "HC" ? t.find((x) => x.court === "DISTRICT" && x.state === state) : undefined;
    if (hit) {
      setCourt(hit.court ?? "TRIBUNAL"); setPlace(hit.tribunal ?? hit.state ?? ""); setKind(hit.id);
      setFilled(`From the matter: ${hit.tribunal ?? hit.state}. Check the proceeding before you calculate.`);
    } else if (m.court !== "TRIBUNAL" && state) {
      setCourt("DISTRICT"); setPlace(state);
      setFilled(`From the matter: ${state}.`);
    } else {
      setFilled(m.court === "TRIBUNAL" ? `No fee table for this matter's tribunal${m.tribunal ? ` (${m.tribunal})` : ""} yet: pick it below if it is listed.`
        : "Could not tell the State from the matter: pick it below.");
    }
  }
  function pickMatter(id: string) {
    const c = cases.find((x) => String(x.id) === id);
    if (c) applyMatter(c, types);
    else { setCaseId(""); setFilled(""); }
  }

  const placeOf = (t: FeeType) => (t.court === "DISTRICT" ? t.state : t.tribunal) ?? "Other";
  const places = (c: string) => [...new Set(types.filter((t) => t.court === c).map(placeOf))].sort();
  function pick(id: string) { setKind(id); setRes(null); }
  const covered = places("DISTRICT");  // States with a fee table
  const stateList = (c: string) => (c === "DISTRICT" ? STATES : places(c));
  function pickForum(c: string, p = "") {
    const saved = c === "DISTRICT" ? localStorage.getItem(FEE_STATE_KEY) || "" : "";
    const where = p || (stateList(c).includes(place) ? place : saved || stateList(c).find((x) => c !== "DISTRICT" || covered.includes(x)) || "");
    if (c === "DISTRICT" && where) localStorage.setItem(FEE_STATE_KEY, where);
    setCourt(c); setPlace(where); setFind(""); setRes(null);
    const first = types.find((t) => t.court === c && placeOf(t) === where);
    if (first) pick(first.id);
  }
  function pickFound(id: string) {
    const t = types.find((x) => x.id === id);
    if (!t) return;
    setCourt(t.court ?? "TRIBUNAL"); setPlace(placeOf(t)); setFind(""); pick(id);
  }

  const shown = types.filter((t) => t.court === court && placeOf(t) === place);
  const groups = [...new Set(shown.map((t) => t.group))];
  const findWords = find.toLowerCase().split(/\s+/).filter(Boolean);
  const found = findWords.length ? types.filter((t) => matches(findWords, t.label, t.tribunal, t.state, t.basis, t.group)) : [];
  const chosen = shown.find((t) => t.id === kind);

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
            <Label hint="fills the tribunal or the State">Matter</Label>
            <Select value={caseId} onChange={(e) => pickMatter(e.target.value)}>
              <option value="">— none —</option>
              {cases.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
            </Select>
            {filled && caseId && <p className="mt-1.5 text-xs text-muted">{filled}</p>}
          </div>
          <Input value={find} onChange={(e) => setFind(e.target.value)} placeholder="Search: NCLT 241, ITAT, CESTAT, DRT, Maharashtra plaint…" aria-label="Search fees" />
          {findWords.length > 0 ? (
            found.length ? (
              <ul className="max-h-64 divide-y divide-line overflow-y-auto rounded-lg border border-line">
                {found.map((t) => (
                  <li key={t.id}>
                    <button type="button" onClick={() => pickFound(t.id)} className="w-full px-3 py-2 text-left hover:bg-surface-2">
                      <span className="text-sm text-ink">{t.label}{t.verified ? "" : " (check)"}</span>
                      <span className="block text-xs text-muted">{placeOf(t)}</span>
                    </button>
                  </li>
                ))}
              </ul>
            ) : <p className="text-sm text-muted">Nothing found. Try another word, or pick below.</p>
          ) : (
            <>
              <div>
                <Label>Where</Label>
                <ForumTabs forums={FEE_FORUMS} value={court} onPick={(c) => pickForum(c)} />
              </div>
              <div>
                <Label>{court === "DISTRICT" ? "Your State" : "Tribunal / commission"}</Label>
                <Select value={place} onChange={(e) => pickForum(court, e.target.value)}>
                  {court === "DISTRICT" ? (
                    <>
                      <optgroup label="Fee table in Nyay Apex">{covered.map((p) => <option key={p} value={p}>{p}</option>)}</optgroup>
                      <optgroup label="Not covered yet">{STATES.filter((p) => !covered.includes(p)).map((p) => <option key={p} value={p}>{p}</option>)}</optgroup>
                    </>
                  ) : places(court).map((p) => <option key={p} value={p}>{p}</option>)}
                </Select>
              </div>
              {court === "DISTRICT" && !shown.length ? (
                <Alert tone="warn">
                  The court fee scale for {place || "this State"} is not in Nyay Apex yet: work it out from the State&apos;s Court-fees Act or ask the Registry.
                  Tribunal and commission fees are set by central rules and apply in {place || "every State"} too: see the other tab.
                </Alert>
              ) : (
              <div>
                <Label>Proceeding</Label>
                <Select value={kind} onChange={(e) => pick(e.target.value)}>
                  {groups.length > 1 ? groups.map((g) => (
                    <optgroup key={g} label={g}>
                      {shown.filter((t) => t.group === g).map((t) => <option key={t.id} value={t.id}>{t.label}{t.verified ? "" : " (check)"}</option>)}
                    </optgroup>
                  )) : shown.map((t) => <option key={t.id} value={t.id}>{t.label}{t.verified ? "" : " (check)"}</option>)}
                </Select>
                {chosen && <p className="mt-1.5 text-xs text-muted">{chosen.basis}{chosen.ref && <> · <LawLink r={chosen.ref} /></>}</p>}
                <DraftLinks drafts={chosen?.drafts} />
              </div>
              )}
            </>
          )}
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
        <p className="mt-3 text-xs text-muted">State court fees: Gujarat, Maharashtra, Haryana, Karnataka, Rajasthan, Kerala and Goa (ad valorem scale). Other States are not covered yet.</p>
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
          <p className="mt-3 text-xs text-muted">Basis: {res.basis}{chosen?.ref && <> · <LawLink r={chosen.ref} /></>}</p>
          <DraftLinks drafts={chosen?.drafts} />
          {res.warnings.map((w, i) => <div key={i} className="mt-2"><Alert tone="warn">{w}</Alert></div>)}
        </Card>
      )}
    </div>
  );
}

interface DepositType {
  id: string; group: string; label: string; basis: string; verified: boolean;
  inputs: { key: string; label: string }[]; ref?: LawRef | null; drafts?: DraftRef[];
}
interface DepositRes {
  label: string; deposit: number; minimum: number | null; basis: string; steps: string[]; verified: boolean; warnings: string[];
}

/** The amount to deposit before an appeal is heard (GST, Customs, SARFAESI, RDB, Consumer, MSMED, RERA, NI Act). */
function PreDepositCalc() {
  const [types, setTypes] = useState<DepositType[]>([]);
  const [kind, setKind] = useState("");
  const [vals, setVals] = useState<Record<string, string>>({});
  const [res, setRes] = useState<DepositRes | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<DepositType[]>("/api/compliance/pre-deposit/types").then((t) => {
      setTypes(t);
      const asked = t.find((x) => x.id === wanted("deposit"));
      if (asked ?? t[0]) setKind((asked ?? t[0]).id);
    }).catch((e) => setError(e.message));
  }, []);

  const groups = [...new Set(types.map((t) => t.group))];
  const chosen = types.find((t) => t.id === kind);

  function pick(id: string) { setKind(id); setVals({}); setRes(null); setError(null); }

  async function calc() {
    setError(null);
    const values = Object.fromEntries(Object.entries(vals).filter(([, v]) => v !== "").map(([k, v]) => [k, Number(v)]));
    try { setRes(await api<DepositRes>("/api/compliance/pre-deposit", { method: "POST", json: { kind, values } })); }
    catch (e) { setError((e as Error).message); setRes(null); }
  }

  return (
    <div className="grid gap-6 xl:grid-cols-2">
      <Card title="Pre-deposit before appeal">
        <div className="space-y-3">
          <div>
            <Label>Appeal</Label>
            <Select value={kind} onChange={(e) => pick(e.target.value)}>
              {groups.map((g) => (
                <optgroup key={g} label={g}>
                  {types.filter((t) => t.group === g).map((t) => <option key={t.id} value={t.id}>{t.label}{t.verified ? "" : " (check)"}</option>)}
                </optgroup>
              ))}
            </Select>
            {chosen && <p className="mt-1.5 text-xs text-muted">{chosen.basis}{chosen.ref && <> · <LawLink r={chosen.ref} /></>}</p>}
            <DraftLinks drafts={chosen?.drafts} />
          </div>
          {chosen?.inputs.map((i) => (
            <div key={`${kind}-${i.key}`}>
              <Label>{i.label}</Label>
              <Input type="number" min={0} inputMode="numeric" value={vals[i.key] ?? ""} placeholder="0"
                onChange={(e) => { setVals({ ...vals, [i.key]: e.target.value }); setRes(null); }} />
              {Number(vals[i.key]) > 0 && <p className="mt-1 text-xs text-muted">{inr(Number(vals[i.key]))}</p>}
            </div>
          ))}
        </div>
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
        <Button className="mt-4 w-full" onClick={calc} disabled={!chosen || !Object.values(vals).some((v) => Number(v) > 0)}>
          <Calculator className="h-4 w-4" />Work out the deposit
        </Button>
        <p className="mt-3 text-xs text-muted">Read from each section&apos;s text in the Bare Acts library. Income-tax appeals have no deposit in the Act (stay terms are set by the authority), so they are not listed.</p>
      </Card>

      {res && (
        <Card>
          <div className="rounded-lg border-2 border-line p-4">
            <div className="flex items-center justify-between gap-2">
              <div className="text-xs font-medium uppercase tracking-wide text-ink-2">{res.label}</div>
              {res.verified ? <Badge tone="good">from the official text</Badge> : <Badge tone="warn">check before filing</Badge>}
            </div>
            <div className="mt-1 text-2xl font-semibold text-ink">{inr(res.deposit)}</div>
            {res.minimum != null && <div className="mt-1 text-sm text-ink-2">Tribunal may reduce it to {inr(res.minimum)} at the least</div>}
          </div>
          <h3 className="mb-2 mt-4 text-xs font-semibold uppercase tracking-wide text-ink-2">Working</h3>
          <ol className="list-decimal space-y-1 pl-5 text-sm text-ink">{res.steps.map((x, i) => <li key={i}>{x}</li>)}</ol>
          <p className="mt-3 text-xs text-muted">Basis: {res.basis}{chosen?.ref && <> · <LawLink r={chosen.ref} /></>}</p>
          <DraftLinks drafts={chosen?.drafts} />
          {res.warnings.map((w, i) => <div key={i} className="mt-2"><Alert tone="warn">{w}</Alert></div>)}
        </Card>
      )}
    </div>
  );
}
