"use client";

import clsx from "clsx";
import { Briefcase, CheckCircle2 } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Alert, Button, Card, Input, Label, Select } from "@/components/ui";
import { api, type Case } from "@/lib/api";
import { CASE_TYPES, HC_BENCHES, HIGH_COURTS, TRIBUNALS, TRIBUNAL_BENCHES, TRIBUNAL_CASE_TYPES, readCnr, type CourtLevel } from "@/lib/courts";

const LEVELS: { key: CourtLevel; label: string }[] = [
  { key: "DISTRICT", label: "District court" },
  { key: "HC", label: "High Court" },
  { key: "TRIBUNAL", label: "Tribunal" },
  { key: "SC", label: "Supreme Court" },
];
const NUM = /^\s*\d{1,7}\s*(?:-\s*\d{1,7}\s*)?\/\s*(19|20)\d{2}\s*$/;

/** A case in 30 seconds: the court and its number (or CNR). Everything else can be added later in the full form. */
export function QuickCase({ onAdded, title = "Add a case in 30 seconds" }: { onAdded?: (c: Case) => void; title?: string }) {
  const [level, setLevel] = useState<CourtLevel>("DISTRICT");
  const [court, setCourt] = useState("");
  const [bench, setBench] = useState("");
  const [type, setType] = useState("");
  const [num, setNum] = useState("");
  const [cnr, setCnr] = useState("");
  const [name, setName] = useState("");
  const [next, setNext] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [added, setAdded] = useState<Case | null>(null);

  const benches = level === "HC" ? HC_BENCHES[court] : level === "TRIBUNAL" ? TRIBUNAL_BENCHES[court] : undefined;
  const types = level === "TRIBUNAL" ? TRIBUNAL_CASE_TYPES[court] ?? CASE_TYPES.TRIBUNAL : CASE_TYPES[level];
  const cleanCnr = cnr.replace(/[\s-]/g, "").toUpperCase();
  const cnrInfo = readCnr(cleanCnr);
  const usesCnr = level === "DISTRICT" || level === "HC";
  const diary = level === "SC" && type === "Diary no.";

  function problem(): string | null {
    if ((level === "HC" || level === "TRIBUNAL") && !court) return level === "HC" ? "Pick the High Court." : "Pick the tribunal.";
    if (level === "DISTRICT") return cnrInfo ? null : "Enter the 16-character CNR from eCourts, e.g. UPJS010067862026.";
    if (usesCnr && cleanCnr && !cnrInfo) return "A CNR has 16 characters: 4 letters then 12 digits.";
    if (level === "HC" && cnrInfo) return null;
    if (!NUM.test(num)) return "Enter the number with its year, e.g. 5047/2025.";
    return null;
  }

  function pickLevel(l: CourtLevel) {
    setLevel(l); setCourt(""); setBench(""); setType(""); setError(null);
  }
  function pickCourt(v: string) {
    setCourt(v);
    const b = level === "HC" ? HC_BENCHES[v] : level === "TRIBUNAL" ? TRIBUNAL_BENCHES[v] : undefined;
    setBench(b && b.length === 1 ? b[0] : "");
    setType("");
  }

  async function save() {
    const p = problem();
    if (p) { setError(p); return; }
    setSaving(true); setError(null);
    const t = type || (diary ? "" : types[0]);
    const n = num.replace(/\s+/g, "");
    const label = level === "DISTRICT" && cnrInfo ? `Case ${cnrInfo.serial}/${cnrInfo.year} (${cnrInfo.state})`
      : `${t}${n ? ` No. ${n}` : ""}${court ? ` · ${court}` : ""}`.trim();
    try {
      const c = await api<Case>("/api/cases", { method: "POST", json: {
        title: name.trim() || label,
        court_level: level,
        court_name: level === "SC" ? "Supreme Court of India" : court || null,
        court_place: bench || null,
        case_type: diary ? "SLP (C)" : t || "Other",
        case_number: level === "SC" ? (diary ? null : `${t} No. ${n}`) : n || null,
        diary_no: diary ? n : null,
        cnr: usesCnr && cnrInfo ? cleanCnr : null,
        next_hearing: next || null,
        stage: "Filed",
      } });
      setAdded(c); setNum(""); setCnr(""); setName(""); setNext("");
      onAdded?.(c);
    } catch (e) { setError((e as Error).message); }
    setSaving(false);
  }

  return (
    <Card title={<span className="flex items-center gap-2"><Briefcase className="h-4 w-4 text-muted" />{title}</span>}>
      <form className="space-y-3 text-sm" onSubmit={(e) => { e.preventDefault(); save(); }}>
        <p className="text-ink-2">Only the court and the number are needed. Nyay Apex then looks for it in the cause lists every morning and
          reminds you of the hearing. Parties, dates and the rest can be added later.</p>
        <div className="flex flex-wrap gap-1.5" role="tablist" aria-label="Court">
          {LEVELS.map((l) => (
            <button key={l.key} type="button" role="tab" aria-selected={level === l.key} onClick={() => pickLevel(l.key)}
              className={clsx("rounded-full border px-3 py-1 text-xs font-medium",
                level === l.key ? "border-brand bg-brand text-brand-ink" : "border-line bg-surface text-ink-2 hover:bg-surface-2")}>{l.label}</button>
          ))}
        </div>

        {(level === "HC" || level === "TRIBUNAL") && (
          <div className="grid gap-3 sm:grid-cols-2">
            <div><Label>{level === "HC" ? "High Court" : "Tribunal"}</Label>
              <Select value={court} onChange={(e) => pickCourt(e.target.value)}>
                <option value="">Choose…</option>
                {(level === "HC" ? HIGH_COURTS : TRIBUNALS).map((c) => <option key={c}>{c}</option>)}
              </Select></div>
            {benches && benches.length > 1 && (
              <div><Label>Bench</Label>
                <Select value={bench} onChange={(e) => setBench(e.target.value)}>
                  <option value="">Choose…</option>{benches.map((b) => <option key={b}>{b}</option>)}
                </Select></div>
            )}
          </div>
        )}

        {level === "DISTRICT" ? (
          <div><Label hint="on eCourts, 16 characters">CNR number</Label>
            <Input value={cnr} onChange={(e) => setCnr(e.target.value)} placeholder="UPJS010067862026" className="font-mono uppercase" maxLength={20} autoComplete="off" />
            {cnrInfo && <p className="mt-1 text-xs text-ink-2">{cnrInfo.state} · case {cnrInfo.serial} of {cnrInfo.year}</p>}</div>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            <div><Label>Case type</Label>
              <Select value={type} onChange={(e) => setType(e.target.value)}>
                {(level === "SC" ? [...types, "Diary no."] : types).map((t) => <option key={t}>{t}</option>)}
              </Select></div>
            <div><Label hint="with year">{diary ? "Diary no." : "Case no."}</Label>
              <Input value={num} onChange={(e) => setNum(e.target.value)} placeholder="5047/2025" inputMode="numeric" className="font-mono" maxLength={30} autoComplete="off" /></div>
            {level === "HC" && (
              <div className="sm:col-span-2"><Label hint="instead of the number, if you have it">CNR</Label>
                <Input value={cnr} onChange={(e) => setCnr(e.target.value)} placeholder="UPHC010012342025" className="font-mono uppercase" maxLength={20} autoComplete="off" /></div>
            )}
          </div>
        )}

        <div className="grid gap-3 sm:grid-cols-2">
          <div><Label hint="optional">Name for the case</Label>
            <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="Sharma v. State" maxLength={300} /></div>
          <div><Label hint="optional">Next hearing</Label>
            <Input type="date" value={next} onChange={(e) => setNext(e.target.value)} /></div>
        </div>

        {error && <Alert tone="bad">{error}</Alert>}
        {added && !error && (
          <Alert tone="good"><span className="inline-flex flex-wrap items-center gap-1"><CheckCircle2 className="h-4 w-4" />Added “{added.title}”.
            <Link href={`/matter?id=${added.id}`} className="font-medium underline">Open it</Link> to add parties, documents and dates, or add the next case.</span></Alert>
        )}
        <Button type="submit" loading={saving} className="w-full sm:w-auto">Add case</Button>
      </form>
    </Card>
  );
}
