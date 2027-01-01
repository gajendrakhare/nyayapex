"use client";

import clsx from "clsx";
import { Briefcase, ClipboardPaste, Layers, Pencil, Plus, Trash2, X } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select, StatusBadge, fmtDate } from "@/components/ui";
import { QuickCase } from "@/components/QuickCase";
import { api, type Case, type CaseDetails } from "@/lib/api";
import {
  ALL_STAGES, CASE_STATUSES, CASE_TYPES, CLIENT_SIDES, COURT_LEVELS, DISPOSAL_NATURES, ECOURTS_STAGES, ECOURTS_URL, HINTS, STAGES,
  courtLine, levelLabel, levelOf, parseEcourts, readCnr, type CourtLevel, DISTRICT_COURTS, DISTRICT_PLACES, HC_BENCHES, HIGH_COURTS,
  STATE_FORUMS, STATES, TRIBUNAL_BENCHES, TRIBUNAL_CASE_TYPES, TRIBUNALS } from "@/lib/courts";
import { DISTRICT_STATES, DISTRICTS_BY_STATE, stateOfDistrict } from "@/lib/districts";

/** State code from a CNR number ("UPJS01..." -> UP); OR and DD are older codes. */
const cnrState = (cnr: string | null | undefined) => {
  const code = (cnr ?? "").replace(/[\s-]/g, "").toUpperCase().slice(0, 2);
  const c = code === "OR" ? "OD" : code === "DD" ? "DN" : code;
  return DISTRICTS_BY_STATE[c] ? c : undefined;
};

const PRIORITIES = ["Urgent", "High", "Normal", "Low"];
const LAST_LEVEL = "nyay.lastCourtLevel";

type Draft = Omit<Case, "id" | "days_left" | "file_location" | "stage_since">;
const emptyFor = (level: CourtLevel): Draft => ({ title: "", diary_no: "", case_number: "", case_type: CASE_TYPES[level][0], bench: "",
  stage: "Drafting", priority: "Normal", next_hearing: null, limitation_expiry: null, filing_status: "NOT READY", defects: 0,
  court_level: level, court_name: level === "SC" ? "Supreme Court of India" : "", court_place: "", cnr: "" });

function lastLevel(): CourtLevel {
  try { const v = localStorage.getItem(LAST_LEVEL); if (v && COURT_LEVELS.some((l) => l.key === v)) return v as CourtLevel; } catch { /* private mode */ }
  return "DISTRICT";
}

export default function CasesPage() {
  const [cases, setCases] = useState<Case[]>([]);
  const [stage, setStage] = useState("");
  const [court, setCourt] = useState<"" | CourtLevel>("");
  const [q, setQ] = useState("");
  const [editing, setEditing] = useState<Case | Draft | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [picked, setPicked] = useState<Set<number>>(new Set());
  const [bulk, setBulk] = useState(false);
  const toggle = (id: number) => setPicked((p) => { const n = new Set(p); if (n.has(id)) n.delete(id); else n.add(id); return n; });

  const [quick, setQuick] = useState(false);
  const load = useCallback(() => api<Case[]>("/api/cases").then((cs) => { setCases(cs); setQuick((q) => q || cs.length === 0); })
    .catch((e) => setError(e.message)), []);
  useEffect(() => { load(); }, [load]);

  const shown = useMemo(() => cases.filter((c) =>
    (!stage || c.stage === stage) && (!court || levelOf(c) === court) &&
    (!q || `${c.title} ${c.diary_no ?? ""} ${c.case_number ?? ""} ${c.bench ?? ""} ${c.court_name ?? ""} ${c.court_place ?? ""} ${c.cnr ?? ""} ${c.details?.petitioner ?? ""} ${c.details?.respondent ?? ""} ${c.details?.fir_no ?? ""}`
      .toLowerCase().includes(q.toLowerCase()))), [cases, stage, court, q]);
  const levels = COURT_LEVELS.filter((l) => cases.some((c) => levelOf(c) === l.key));
  const stages = ALL_STAGES.filter((s) => cases.some((c) => c.stage === s));

  // Only evaluated once matters have loaded on the client (never during prerender)
  const today = shown.length ? new Date().toISOString().slice(0, 10) : "";

  return (
    <>
      <PageHeader title="Cases & Hearings" subtitle="Every matter in every court — district, High Court, tribunal, Supreme Court — with its next date and limitation, shared across the chamber."
        actions={<>
          <Button variant="secondary" onClick={() => setQuick((q) => !q)}>{quick ? "Hide quick add" : "Quick add"}</Button>
          <Button onClick={() => setEditing(emptyFor(lastLevel()))}><Plus className="h-4 w-4" />New matter</Button>
        </>} />
      {error && <div className="mb-4"><Alert tone="bad">{error}</Alert></div>}
      {quick && <div className="mb-4"><QuickCase onAdded={() => load()} title={cases.length ? "Quick add a case" : "Add your first case in 30 seconds"} /></div>}

      <Card pad={false}>
        <div className="flex flex-col gap-3 border-b border-line p-4 sm:flex-row sm:items-center">
          <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search title, number, CNR, party, FIR…" className="sm:max-w-xs" />
          {levels.length > 1 && (
            <Select value={court} onChange={(e) => setCourt(e.target.value as "" | CourtLevel)} className="sm:w-44" aria-label="Court">
              <option value="">All courts</option>
              {levels.map((l) => <option key={l.key} value={l.key}>{l.label} ({cases.filter((c) => levelOf(c) === l.key).length})</option>)}
            </Select>
          )}
          <div className="flex flex-wrap gap-1.5">
            {["", ...stages].map((s) => (
              <button key={s || "all"} onClick={() => setStage(s)}
                className={clsx("rounded-full border px-3 py-1 text-xs transition",
                  stage === s ? "border-brand bg-brand text-brand-ink" : "border-line text-ink-2 hover:border-brand/40")}>
                {s || "All"} <span className="opacity-70">{s ? cases.filter((c) => c.stage === s).length : cases.length}</span>
              </button>
            ))}
          </div>
        </div>
        {picked.size > 0 && (
          <div className="flex flex-wrap items-center gap-2 border-b border-line bg-accent-soft/40 px-4 py-2 text-sm">
            <span className="font-medium text-ink">{picked.size} selected</span>
            <Button variant="secondary" onClick={() => setBulk(true)}><Layers className="h-4 w-4" />Update together</Button>
            <Button variant="ghost" onClick={() => setPicked(new Set())}>Clear</Button>
          </div>
        )}

        {shown.length ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-surface-2 text-left text-xs text-ink-2">
                <tr>
                  <th className="w-10 pl-4"><input type="checkbox" aria-label="Select all shown"
                    checked={shown.length > 0 && shown.every((c) => picked.has(c.id))}
                    onChange={(e) => setPicked(e.target.checked ? new Set(shown.map((c) => c.id)) : new Set())} /></th>
                  <th className="px-3 py-2.5 font-medium">Matter</th><th className="px-3 py-2.5 font-medium">Stage</th>
                  <th className="hidden px-3 py-2.5 font-medium lg:table-cell">Bench</th><th className="px-3 py-2.5 font-medium">Next hearing</th>
                  <th className="hidden px-3 py-2.5 font-medium md:table-cell">Limitation</th><th className="px-3 py-2.5 font-medium">Status</th><th className="w-20" />
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {shown.map((c) => (
                  <tr key={c.id} className="hover:bg-surface-2/60">
                    <td className="pl-4"><input type="checkbox" checked={picked.has(c.id)} onChange={() => toggle(c.id)} aria-label={`Select ${c.title}`} /></td>
                    <td className="px-3 py-3">
                      <div className="flex items-center gap-2 font-medium text-ink">
                        <Link href={`/matter?id=${c.id}`} className="hover:text-brand hover:underline dark:hover:text-accent">{c.title}</Link>
                        {(c.priority === "Urgent" || c.priority === "High") && <Badge tone={c.priority === "Urgent" ? "bad" : "warn"}>{c.priority}</Badge>}
                      </div>
                      <div className="text-xs text-muted">
                        <span className="mr-1.5 rounded bg-surface-2 px-1.5 py-px text-[10px] font-medium uppercase tracking-wide text-ink-2">{levelLabel(c)}</span>
                        {c.case_number || c.case_type}{c.diary_no ? ` · Diary ${c.diary_no}` : ""}{levelOf(c) !== "SC" ? ` · ${courtLine(c)}` : ""}
                      </div>
                    </td>
                    <td className="px-3 py-3"><Badge>{c.stage}</Badge></td>
                    <td className="hidden px-3 py-3 text-ink-2 lg:table-cell">{c.bench || "—"}</td>
                    <td className="whitespace-nowrap px-3 py-3 tabular-nums text-ink">{fmtDate(c.next_hearing)}</td>
                    <td className={clsx("hidden whitespace-nowrap px-3 py-3 tabular-nums md:table-cell",
                      c.limitation_expiry && c.limitation_expiry < today ? "text-bad-ink" : "text-ink-2")}>{fmtDate(c.limitation_expiry)}</td>
                    <td className="px-3 py-3">{levelOf(c) === "DISTRICT"
                      ? <Badge tone={c.details?.case_status === "Disposed" ? "neutral" : "accent"}>{c.details?.case_status || "Pending"}</Badge>
                      : <StatusBadge status={c.filing_status} />}</td>
                    <td className="px-3 py-3">
                      <div className="flex justify-end">
                        <Button variant="ghost" onClick={() => setEditing(c)} title="Edit"><Pencil className="h-4 w-4" /></Button>
                        <Button variant="danger" title="Delete" onClick={async () => { if (confirm(`Delete "${c.title}"?`)) { await api(`/api/cases/${c.id}`, { method: "DELETE" }); load(); } }}>
                          <Trash2 className="h-4 w-4" /></Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <Empty icon={Briefcase} title={cases.length ? "No matters match the filter" : "No matters yet"}>Add your first matter to start tracking hearings and limitation.</Empty>}
      </Card>

      {editing && <CaseForm value={editing} onClose={() => setEditing(null)} onSaved={() => { setEditing(null); load(); }} />}
      {bulk && <BulkForm ids={[...picked]} onClose={() => setBulk(false)} onSaved={() => { setBulk(false); setPicked(new Set()); load(); }} />}
    </>
  );
}

const OTHER = "__other__";

/** A real dropdown of the usual choices, with "Other (type it)" for anything else (e.g. a name as written on eCourts). */
function Pick({ value, options, onChange, placeholder, label, maxLength }: {
  value: string; options: string[]; onChange: (v: string) => void; placeholder?: string; label: string; maxLength?: number }) {
  const [typing, setTyping] = useState(false);
  const shown = options.filter((o) => o !== "Other");  // "Other (type it)" below covers it
  const other = typing || (!!value && !shown.includes(value));
  return (
    <div className="space-y-1.5">
      <Select value={other ? OTHER : value} aria-label={label}
        onChange={(e) => { const v = e.target.value; setTyping(v === OTHER); onChange(v === OTHER ? "" : v); }}>
        {!value && !other && <option value="">Select…</option>}
        {shown.map((o) => <option key={o} value={o}>{o}</option>)}
        <option value={OTHER}>Other (type it)</option>
      </Select>
      {other && <Input value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} autoFocus={typing}
        maxLength={maxLength} aria-label={`${label} (typed)`} />}
    </div>
  );
}

/** Benches to offer for a High Court or tribunal; null = type the place (suggestions from the district list). */
function benchesFor(level: CourtLevel, court: string): string[] | null {
  if (level === "HC") return HC_BENCHES[court] ?? null;
  if (level === "TRIBUNAL") return TRIBUNAL_BENCHES[court] ?? (STATE_FORUMS.includes(court) ? STATES : null);
  return null;
}

function CaseForm({ value, onClose, onSaved }: { value: Case | Draft; onClose: () => void; onSaved: () => void }) {
  const [f, setF] = useState<Draft>({ ...emptyFor(levelOf(value)), ...value, court_level: levelOf(value) });
  const level = levelOf(f);
  const hint = HINTS[level];
  // District courts and High Courts are on eCourts: the form follows its case-status page
  const ecourts = level === "DISTRICT" || level === "HC";
  const d: CaseDetails = f.details ?? {};
  // District court: State -> district -> court. The State is not saved: it follows from the CNR or the district.
  const [stCode, setStCode] = useState(() => cnrState(value.cnr) ?? stateOfDistrict(value.court_place) ?? "");
  const stageList = STAGES[level].includes(f.stage) ? STAGES[level] : [f.stage, ...STAGES[level]];
  const setLevel = (l: CourtLevel) => {
    if (l === level) return;
    setF({ ...f, court_level: l, case_type: CASE_TYPES[l][0], stage: STAGES[l].includes(f.stage) ? f.stage : "Drafting",
      court_name: l === "SC" ? "Supreme Court of India" : "", diary_no: l === "SC" ? f.diary_no : "", cnr: HINTS[l].cnr ? f.cnr : "",
      court_place: "" });
    if (l === "DISTRICT" && !stCode) setStCode(cnrState(f.cnr) ?? "");
  };
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [paste, setPaste] = useState<string | null>(null);
  const [filled, setFilled] = useState<string | null>(null);
  const id = "id" in value ? value.id : null;
  const set = (k: keyof Draft) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setF({ ...f, [k]: e.target.value === "" && (k === "next_hearing" || k === "limitation_expiry") ? null : e.target.value });
  const setD = (k: keyof CaseDetails) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const v = e.target.value;
    // a disposed case is also disposed in the chamber's own stages
    setF({ ...f, details: { ...d, [k]: v }, ...(k === "case_status" && v === "Disposed" && STAGES[level].includes("Disposed") ? { stage: "Disposed" } : {}) });
  };
  const courtName = f.court_name ?? "";
  const benches = benchesFor(level, courtName);
  const types = level === "TRIBUNAL" ? TRIBUNAL_CASE_TYPES[courtName] ?? CASE_TYPES.TRIBUNAL : CASE_TYPES[level];
  /** A new High Court or tribunal: offer its own benches and case types; a single bench is filled in. */
  const setCourtName = (v: string) => {
    const b = benchesFor(level, v);
    const t = level === "TRIBUNAL" ? TRIBUNAL_CASE_TYPES[v] ?? CASE_TYPES.TRIBUNAL : null;
    setF({ ...f, court_name: v,
      ...(b ? { court_place: b.length === 1 ? b[0] : b.includes(f.court_place ?? "") ? f.court_place : "" } : {}),
      ...(t && !t.includes(f.case_type) ? { case_type: t[0] } : {}) });
  };
  const districts = stCode ? DISTRICTS_BY_STATE[stCode].districts : [];
  const pickState = (name: string) => {
    const code = DISTRICT_STATES.find((s) => s.name === name)?.code ?? "";
    setStCode(code);
    if (code && !DISTRICTS_BY_STATE[code].districts.includes(f.court_place ?? "")) setF({ ...f, court_place: "" });
  };
  const setCnr = (e: React.ChangeEvent<HTMLInputElement>) => {
    const v = e.target.value;
    const code = cnrState(v);
    if (level === "DISTRICT" && code && code !== stCode && readCnr(v)) {  // a full CNR names the State
      setStCode(code);
      setF({ ...f, cnr: v, ...(DISTRICTS_BY_STATE[code].districts.includes(f.court_place ?? "") ? {} : { court_place: "" }) });
    } else setF({ ...f, cnr: v });
  };
  const cnr = readCnr(f.cnr);
  const criminal = /crim|bail|fir|138|ndps|pocso|sessions|magistrate|complaint/i.test(`${f.case_type} ${f.court_name ?? ""}`) ||
    !!(d.fir_no || d.police_station || d.acts_sections);

  /** Fill the form from the text of an eCourts case-status page the advocate copied. Nothing is fetched from eCourts. */
  function fillFromPaste() {
    const p = parseEcourts(paste ?? "");
    const n = Object.keys(p).length;
    if (!n) { setFilled("Nothing recognised. Copy the whole case-status page (Ctrl+A, Ctrl+C) and paste it here."); return; }
    const { case_type, registration_no, cnr: pc, next_hearing, bench, stage, ...rest } = p;
    const title = f.title.trim() || (rest.petitioner && rest.respondent ? `${rest.petitioner} v. ${rest.respondent}` : f.title);
    setF({ ...f, title: title.slice(0, 300), case_type: (case_type ?? f.case_type).slice(0, 40), case_number: registration_no ?? f.case_number,
      cnr: pc ?? f.cnr, next_hearing: next_hearing ?? f.next_hearing, bench: bench ?? f.bench,
      ...(rest.case_status === "Disposed" && STAGES[level].includes("Disposed") ? { stage: "Disposed" } : {}),
      details: { ...d, ...rest, ...(stage ? { ecourts_stage: stage } : {}), ...(case_type ? { ecourts_case_type: case_type } : {}) } });
    const pasted = cnrState(pc);
    if (pasted && level === "DISTRICT") setStCode(pasted);
    setPaste(null);
    setFilled(`${n} fields filled from the eCourts page. Check them before saving.`);
  }

  async function save() {
    setSaving(true); setError(null);
    const details = Object.fromEntries(Object.entries(d).filter(([, v]) => v !== "" && v !== undefined));
    try {
      await api(id ? `/api/cases/${id}` : "/api/cases", { method: id ? "PATCH" : "POST", json: {
        ...f, defects: Math.max(0, Math.floor(Number(f.defects) || 0)), diary_no: level === "SC" ? f.diary_no || null : null, cnr: hint.cnr ? (f.cnr ?? "").replace(/[\s-]/g, "").toUpperCase() || null : null,
        court_name: f.court_name || null, court_place: hint.place ? f.court_place || null : null,
        details: Object.keys(details).length ? details : null } });
      try { localStorage.setItem(LAST_LEVEL, level); } catch { /* private mode */ }
      onSaved();
    } catch (e) { setError((e as Error).message); setSaving(false); }
  }

  const sub = "pt-1 text-[11px] font-semibold uppercase tracking-wide text-muted";
  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative flex h-full w-full max-w-md flex-col bg-surface shadow-2xl">
        <div className="flex items-center justify-between border-b border-line px-5 py-4">
          <h2 className="font-semibold text-ink">{id ? "Edit matter" : "New matter"}</h2>
          <button onClick={onClose} className="rounded p-1 text-ink-2 hover:bg-surface-2"><X className="h-5 w-5" /></button>
        </div>
        <div className="flex-1 space-y-3 overflow-y-auto p-5">
          <div>
            <Label>Court</Label>
            <div className="mt-1 flex flex-wrap gap-1.5" role="radiogroup" aria-label="Court">
              {COURT_LEVELS.map((l) => (
                <button key={l.key} type="button" role="radio" aria-checked={level === l.key} onClick={() => setLevel(l.key)}
                  className={clsx("rounded-full border px-3 py-1 text-xs transition",
                    level === l.key ? "border-brand bg-brand text-brand-ink" : "border-line text-ink-2 hover:border-brand/40")}>{l.label}</button>
              ))}
            </div>
          </div>

          {ecourts && (paste === null
            ? <button type="button" onClick={() => { setPaste(""); setFilled(null); }}
                className="flex w-full items-center gap-2 rounded-lg border border-dashed border-brand/40 px-3 py-2 text-left text-xs text-ink-2 hover:bg-surface-2">
                <ClipboardPaste className="h-4 w-4 shrink-0 text-brand dark:text-accent" />
                <span><span className="font-medium text-ink">Paste the eCourts case status</span> to fill this form: open the case on eCourts, select the page (Ctrl+A), copy and paste it here.</span>
              </button>
            : <div className="space-y-2 rounded-lg border border-line p-3">
                <Label>eCourts case-status page</Label>
                <textarea value={paste} onChange={(e) => setPaste(e.target.value)} rows={6} autoFocus
                  placeholder={"Case Type : Misc. Civil Cases\nFiling Number : 2874/2026   Filing Date: 14-10-2026\nRegistration Number : 234/2026 …"}
                  className="w-full rounded-md border border-line bg-surface px-2 py-1.5 font-mono text-xs text-ink" />
                <div className="flex justify-end gap-2">
                  <Button variant="ghost" onClick={() => setPaste(null)}>Cancel</Button>
                  <Button variant="secondary" onClick={fillFromPaste} disabled={!paste.trim()}>Fill form</Button>
                </div>
              </div>)}
          {filled && <Alert tone={filled.startsWith("Nothing") ? "warn" : "good"}>{filled}</Alert>}

          <div><Label>Title</Label><Input value={f.title} onChange={set("title")} placeholder="State of X v. Y" maxLength={300} /></div>
          {level === "DISTRICT" && (
            <div className="grid grid-cols-2 gap-3">
              <div><Label>State / UT</Label>
                <Pick label="State" value={DISTRICTS_BY_STATE[stCode]?.name ?? ""} options={DISTRICT_STATES.map((s) => s.name)} onChange={pickState} /></div>
              <div><Label>District</Label>
                {stCode
                  ? <Pick key={`district-${stCode}`} label="District" value={f.court_place ?? ""} options={districts}
                      onChange={(v) => setF({ ...f, court_place: v })} placeholder="District / city" maxLength={120} />
                  : f.court_place
                    ? <Input value={f.court_place} onChange={set("court_place")} aria-label="District (typed)" maxLength={120} />
                    : <Select disabled aria-label="District"><option>Pick the State first</option></Select>}</div>
              <div className="col-span-2"><Label>Court</Label>
                <Pick label="Court" value={courtName} onChange={setCourtName} options={DISTRICT_COURTS} placeholder={hint.court} maxLength={200} /></div>
            </div>
          )}
          {level !== "SC" && level !== "DISTRICT" && (
            <div className="grid grid-cols-2 gap-3">
              <div className={hint.place ? "" : "col-span-2"}>
                <Label>{level === "HC" ? "High Court" : "Forum"}</Label>
                {hint.courtList.length > 0
                  ? <Pick key={`court-${level}`} label={level === "HC" ? "High Court" : "Forum"} value={courtName} onChange={setCourtName}
                      options={level === "HC" ? HIGH_COURTS : TRIBUNALS} placeholder={hint.court} maxLength={200} />
                  : <Input value={courtName} onChange={set("court_name")} placeholder={hint.court} maxLength={200} />}
              </div>
              {hint.place && <div>
                <Label hint={level === "HC" ? "seat / bench" : undefined}>
                  {level === "HC" || (level === "TRIBUNAL" && benches && benches !== STATES) ? "Bench" : level === "TRIBUNAL" && benches === STATES ? "State" : "District / city"}</Label>
                {benches
                  ? <Pick key={`bench-${courtName}`} label="Bench" value={f.court_place ?? ""} options={benches}
                      onChange={(v) => setF({ ...f, court_place: v })} placeholder="Bench / place" maxLength={120} />
                  : <><Input value={f.court_place ?? ""} onChange={set("court_place")} placeholder={level === "HC" ? "Pick the High Court first" : "Lucknow"}
                      list="district-places" disabled={level === "HC" && !courtName} maxLength={120} />
                    <datalist id="district-places">{DISTRICT_PLACES.map((p) => <option key={p} value={p} />)}</datalist></>}
              </div>}
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <div className={level === "SC" || hint.cnr ? "" : "col-span-2"}>
              <Label hint={ecourts ? "as on eCourts" : undefined}>Case type</Label>
              <Pick key={`type-${level}-${courtName}`} label="Case type" value={f.case_type} options={types}
                onChange={(v) => setF({ ...f, case_type: v })} placeholder={types[0]} maxLength={40} />
            </div>
            {level === "SC"
              ? <div><Label hint="with year">Diary no.</Label><Input value={f.diary_no ?? ""} onChange={set("diary_no")} placeholder="34272/2026" maxLength={50} /></div>
              : hint.cnr && <div><Label hint="16 characters">CNR number</Label><Input value={f.cnr ?? ""} onChange={setCnr} placeholder="UPJS010067862026" className="font-mono uppercase" maxLength={20} /></div>}
          </div>
          {hint.cnr && !cnr && (f.cnr ?? "").replace(/[\s-]/g, "").length > 0 &&
            <p className="-mt-1 text-xs text-warn-ink">A CNR has 16 characters: 4 letters then 12 digits, e.g. UPJS010067862026.</p>}
          {cnr && <p className="-mt-1 text-xs text-ink-2">CNR: {cnr.state} · establishment {cnr.establishment} · case {cnr.serial} of {cnr.year}</p>}

          {ecourts ? (
            <div className="grid grid-cols-2 gap-3">
              <div><Label>Filing no.</Label><Input value={d.filing_no ?? ""} onChange={setD("filing_no")} placeholder="2874/2026" className="font-mono" /></div>
              <div><Label>Filing date</Label><Input type="date" value={d.filing_date ?? ""} onChange={setD("filing_date")} /></div>
              <div><Label>Registration no.</Label><Input value={f.case_number ?? ""} onChange={set("case_number")} placeholder="234/2026" className="font-mono" maxLength={80} /></div>
              <div><Label>Registration date</Label><Input type="date" value={d.registration_date ?? ""} onChange={setD("registration_date")} /></div>
              <div><Label>First hearing date</Label><Input type="date" value={d.first_hearing ?? ""} onChange={setD("first_hearing")} /></div>
              <div><Label>Next hearing date</Label><Input type="date" value={f.next_hearing ?? ""} onChange={set("next_hearing")} /></div>
            </div>
          ) : (
            <div><Label hint={level === "SC" ? "tracks the cause lists" : undefined}>Case number</Label>
              <Input value={f.case_number ?? ""} onChange={set("case_number")} placeholder={hint.number} className="font-mono" maxLength={80} /></div>
          )}

          <div><Label>{ecourts ? "Court number and judge" : "Bench"}</Label><Input value={f.bench ?? ""} onChange={set("bench")} maxLength={200} placeholder={level === "DISTRICT" ? "1-District and Sessions Judge" : hint.bench} /></div>

          {ecourts && (
            <div className="grid grid-cols-2 gap-3">
              <div><Label>Case status</Label><Select value={d.case_status || "Pending"} onChange={setD("case_status")}>{CASE_STATUSES.map((t) => <option key={t}>{t}</option>)}</Select></div>
              <div><Label hint="as on eCourts">Stage of case</Label>
                <Input value={d.ecourts_stage ?? ""} onChange={setD("ecourts_stage")} list="ecourts-stages" placeholder="Steps" />
                <datalist id="ecourts-stages">{ECOURTS_STAGES.map((t) => <option key={t} value={t} />)}</datalist></div>
              {d.case_status === "Disposed" && <>
                <div><Label>Decision date</Label><Input type="date" value={d.decision_date ?? ""} onChange={setD("decision_date")} /></div>
                <div><Label>Nature of disposal</Label>
                  <Input value={d.disposal_nature ?? ""} onChange={setD("disposal_nature")} list="disposal-natures" placeholder="Dismissed" />
                  <datalist id="disposal-natures">{DISPOSAL_NATURES.map((t) => <option key={t} value={t} />)}</datalist></div>
              </>}
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <div><Label hint={ecourts ? "chamber's own" : undefined}>Working stage</Label><Select value={f.stage} onChange={set("stage")}>{stageList.map((t) => <option key={t}>{t}</option>)}</Select></div>
            <div><Label>Priority</Label><Select value={f.priority} onChange={set("priority")}>{PRIORITIES.map((t) => <option key={t}>{t}</option>)}</Select></div>
            {!ecourts && <div><Label>Next hearing</Label><Input type="date" value={f.next_hearing ?? ""} onChange={set("next_hearing")} /></div>}
            <div><Label>Limitation expiry</Label><Input type="date" value={f.limitation_expiry ?? ""} onChange={set("limitation_expiry")} /></div>
          </div>

          {ecourts && <>
            <p className={sub}>Parties</p>
            <div className="grid grid-cols-2 gap-3">
              <div><Label>Petitioner / plaintiff</Label><Input value={d.petitioner ?? ""} onChange={setD("petitioner")} /></div>
              <div><Label>Their advocate</Label><Input value={d.petitioner_advocate ?? ""} onChange={setD("petitioner_advocate")} /></div>
              <div><Label>Respondent / defendant</Label><Input value={d.respondent ?? ""} onChange={setD("respondent")} /></div>
              <div><Label>Their advocate</Label><Input value={d.respondent_advocate ?? ""} onChange={setD("respondent_advocate")} /></div>
              <div className="col-span-2"><Label>Our client is</Label>
                <Select value={d.client_side ?? ""} onChange={setD("client_side")}><option value="">—</option>{CLIENT_SIDES.map((t) => <option key={t}>{t}</option>)}</Select></div>
            </div>

            <details open={criminal} className="rounded-lg border border-line px-3 py-2">
              <summary className="cursor-pointer text-xs font-medium text-ink-2">Criminal case: FIR, police station, Acts and sections</summary>
              <div className="mt-3 grid grid-cols-2 gap-3">
                <div><Label>FIR no.</Label><Input value={d.fir_no ?? ""} onChange={setD("fir_no")} placeholder="123" className="font-mono" /></div>
                <div><Label>FIR year</Label><Input value={d.fir_year ?? ""} onChange={setD("fir_year")} placeholder="2026" inputMode="numeric" maxLength={4} /></div>
                <div className="col-span-2"><Label>Police station</Label><Input value={d.police_station ?? ""} onChange={setD("police_station")} /></div>
                <div className="col-span-2"><Label>Acts and sections</Label><Input value={d.acts_sections ?? ""} onChange={setD("acts_sections")} placeholder="BNS 318(4), 61(2)" /></div>
              </div>
            </details>
          </>}

          {/* Readiness at the filing counter; the Registry Compliance check also writes these */}
          <div className="grid grid-cols-2 gap-3">
            <div><Label>{level === "DISTRICT" ? "Filing scrutiny" : "Filing status"}</Label><Select value={f.filing_status} onChange={set("filing_status")}>{["READY", "AT RISK", "NOT READY"].map((t) => <option key={t}>{t}</option>)}</Select></div>
            <div><Label>{level === "SC" || level === "HC" ? "Open registry defects" : level === "DISTRICT" ? "Open objections" : "Open defects"}</Label><Input type="number" min={0} value={f.defects} onChange={set("defects")} /></div>
          </div>
          {hint.cnr && <p className="text-xs text-muted">The CNR is printed on every eCourts order and case-status page. eCourts asks for a CAPTCHA, so Nyay Apex does not read it automatically: check it on <a href={ECOURTS_URL} target="_blank" rel="noopener noreferrer" className="text-brand underline dark:text-accent">eCourts</a> and paste the page above.</p>}
        </div>
        {error && <div className="border-t border-line px-5 pt-3"><Alert tone="bad">{error}</Alert></div>}
        <div className="flex justify-end gap-2 border-t border-line px-5 py-4">
          <Button variant="secondary" onClick={onClose}>Cancel</Button>
          <Button onClick={save} loading={saving} disabled={!f.title.trim() || !f.case_type.trim() || (!!hint.cnr && !!(f.cnr ?? "").trim() && !cnr)}>Save</Button>
        </div>
      </div>
    </div>
  );
}

/** One change applied to many matters, e.g. every matter of a court adjourned to the same date. */
function BulkForm({ ids, onClose, onSaved }: { ids: number[]; onClose: () => void; onSaved: () => void }) {
  const [f, setF] = useState({ stage: "", priority: "", bench: "", next_hearing: "", clear_hearing: false, filing_status: "" });
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const any = !!(f.stage || f.priority || f.bench.trim() || f.next_hearing || f.clear_hearing || f.filing_status);

  async function save() {
    setSaving(true); setError(null);
    try {
      await api("/api/cases/bulk", { method: "POST", json: { ids, stage: f.stage || null, priority: f.priority || null, bench: f.bench.trim() || null,
        next_hearing: f.next_hearing || null, clear_hearing: f.clear_hearing, filing_status: f.filing_status || null } });
      onSaved();
    } catch (e) { setError((e as Error).message); setSaving(false); }
  }

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative flex h-full w-full max-w-md flex-col bg-surface shadow-2xl">
        <div className="flex items-center justify-between border-b border-line px-5 py-4">
          <h2 className="font-semibold text-ink">Update {ids.length} matters</h2>
          <button onClick={onClose} className="rounded p-1 text-ink-2 hover:bg-surface-2"><X className="h-5 w-5" /></button>
        </div>
        <div className="flex-1 space-y-3 overflow-y-auto p-5">
          <p className="text-sm text-ink-2">Only the fields you fill are changed. A new hearing date notifies each matter&apos;s team and client.</p>
          <div className="grid grid-cols-2 gap-3">
            <div><Label>Stage</Label><Select value={f.stage} onChange={(e) => setF({ ...f, stage: e.target.value })}><option value="">No change</option>{ALL_STAGES.map((t) => <option key={t}>{t}</option>)}</Select></div>
            <div><Label>Priority</Label><Select value={f.priority} onChange={(e) => setF({ ...f, priority: e.target.value })}><option value="">No change</option>{PRIORITIES.map((t) => <option key={t}>{t}</option>)}</Select></div>
            <div><Label>Next hearing</Label><Input type="date" value={f.next_hearing} disabled={f.clear_hearing} onChange={(e) => setF({ ...f, next_hearing: e.target.value })} /></div>
            <div><Label>Filing status</Label><Select value={f.filing_status} onChange={(e) => setF({ ...f, filing_status: e.target.value })}><option value="">No change</option>{["READY", "AT RISK", "NOT READY"].map((t) => <option key={t}>{t}</option>)}</Select></div>
          </div>
          <label className="flex items-center gap-2 text-sm text-ink-2"><input type="checkbox" checked={f.clear_hearing} onChange={(e) => setF({ ...f, clear_hearing: e.target.checked, next_hearing: "" })} />Clear the next hearing date</label>
          <div><Label>Bench</Label><Input value={f.bench} onChange={(e) => setF({ ...f, bench: e.target.value })} placeholder="No change" /></div>
        </div>
        {error && <div className="border-t border-line px-5 pt-3"><Alert tone="bad">{error}</Alert></div>}
        <div className="flex justify-end gap-2 border-t border-line px-5 py-4">
          <Button variant="secondary" onClick={onClose}>Cancel</Button>
          <Button onClick={save} loading={saving} disabled={!any}>Apply to {ids.length}</Button>
        </div>
      </div>
    </div>
  );
}
