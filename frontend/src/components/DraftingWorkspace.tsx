"use client";

import { AlertTriangle, CheckCircle2, Circle, ClipboardList, Download, FileCheck2, FileDown, FileSignature, FileText, Landmark, PenLine, RefreshCw, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { DraftCitations } from "@/components/DraftCitations";
import { FillBlanks } from "@/components/FillBlanks";
import { OldLawCheck } from "@/components/OldLawCheck";
import { ReportAI } from "@/components/ReportAI";
import { StampDutyCard } from "@/components/StampDutyCard";
import { ExecutionCard } from "@/components/ExecutionCard";
import { AgreementDates } from "@/components/AgreementDates";
import { CompareVersions } from "@/components/CompareVersions";
import { AgreementCheckCard } from "@/components/AgreementCheckCard";
import { IndustrySelect, PlacePicker } from "@/components/IndiaPickers";
import { AiLabel, Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select, Textarea } from "@/components/ui";
import { api, postDownload, type Case, type Doc, type LintFlag } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { levelOf, tribunalOf } from "@/lib/courts";

type Forum = "DISTRICT" | "TRIBUNAL" | "HC" | "SC" | "AGREEMENT";
type Lang = "en" | "hi";
interface Template {
  id: string; court: Forum; tribunal?: string | null; group: string; group_hi: string; label: string; label_hi: string;
  languages: Lang[]; sections: string[]; sections_hi: string[]; notes: Record<Lang, string[]>;
  limitation?: string[]; fees?: string[];  // calculator entries for this format
  fields?: { key: string; label: string; label_hi?: string; hint: string; list?: string }[];  // an agreement's basic details
}
// Court documents; agreements have their own section (/agreements) built on the same engine
const FORUMS: { key: Forum; label: string }[] = [
  { key: "DISTRICT", label: "District" }, { key: "TRIBUNAL", label: "Tribunal" }, { key: "HC", label: "High Court" }, { key: "SC", label: "Supreme Court" },
];
const forumOf = (level: string | null | undefined): Forum =>
  level === "SC" ? "SC" : level === "HC" ? "HC" : level === "TRIBUNAL" ? "TRIBUNAL" : level === "AGREEMENT" ? "AGREEMENT" : "DISTRICT";
const BLANK_NOTE = "Standard format - no AI used, no charge. Fill every [TO BE FILLED] / [भरें] placeholder; the advocate in charge must verify and approve before filing.";
interface DraftRes { draft: string; flags: LintFlag[]; disclaimer: string; ai_log_id?: number | null }
interface Readiness { ready: boolean; checks: { key: string; ok: boolean; label: string; detail: string }[]; flags: number; citations: { total: number; unknown: number } }
interface ArticleHint { article: string; title: string; because: string[]; already_cited: boolean }
const flagKey = (f: LintFlag) => `${f.line}:${f.match}`;
// the draft is kept in this browser while it is written, so a refresh or a closed tab does not lose it
interface Saved {
  at: number; forum: Forum; tribunal: string; lang: Lang; template: string; label: string; draft: string; aiUsed: boolean;
  disclaimer: string; logId: number | null; form: Record<string, string>; details: Record<string, string>; draftId?: number | null;
}
interface DraftRow { id: number; title: string; template: string; forum: string; chars: number; updated_at: string | null }
const when = (iso: string | null) => iso ? new Date(iso.endsWith("Z") ? iso : iso + "Z").toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "";
// made-up facts for students to practise on: no real person, case or FIR
const PRACTICE: { match: RegExp; facts: string }[] = [
  { match: /bail/, facts: "PRACTICE CASE (fictional). FIR No. 112/2026 dated 14.03.2026, PS Civil Lines, Agra, u/s 115(2), 351(2) BNS. The applicant Ramesh Kumar (32), a tailor, was arrested on 16.03.2026. Allegation: a quarrel with a neighbour over parking, the complainant got a minor injury on the arm (simple hurt as per MLC). The applicant has no previous case, lives with his parents and two children, the charge-sheet has been filed on 10.04.2026, recovery is nil and nothing is to be recovered from him. He is ready to give sureties and to join the trial." },
  { match: /138|cheque|ni_/, facts: "PRACTICE CASE (fictional). The complainant M/s Sharma Traders supplied cloth worth Rs 4,80,000 to the accused Vikas Gupta. Towards the dues the accused gave cheque No. 004512 dated 05.02.2026 for Rs 4,80,000 drawn on a bank at Lucknow. Presented on 12.02.2026, returned unpaid on 13.02.2026 with 'Funds insufficient'; memo received 15.02.2026. Demand notice sent by speed post on 20.02.2026, served on 24.02.2026. No payment within 15 days. The complainant's bank is at Kanpur." },
  { match: /plaint|injunction|suit|o39/, facts: "PRACTICE CASE (fictional). The plaintiff Smt. Sunita Devi owns a house at plot 21, Shastri Nagar, Jaipur, by a registered sale deed of 2011. The defendant, her neighbour, has started building a wall on 2 feet of her land on the east side since 01.04.2026, and threatens to complete it within a week. The plaintiff asks for a permanent injunction, a temporary injunction till the suit is decided, and removal of the part already built. Valuation of the relief: Rs 2,00,000." },
  { match: /writ|226|hc_|art/, facts: "PRACTICE CASE (fictional). The petitioner, a contract teacher in a government school since 2018, was removed by an order dated 02.05.2026 of the District Education Officer without any notice or hearing, on the ground of 'unsatisfactory work'. No complaint or enquiry report was ever given to her. Her representation dated 10.05.2026 is pending. She asks for the order to be quashed and to be taken back with pay." },
  { match: /agr_|employment|nda/, facts: "PRACTICE CASE (fictional). Bright Labs Private Limited, Pune, is appointing Ms. Neha Joshi as Software Engineer from 01.07.2026 at Rs 9,00,000 a year, probation 6 months, notice period 60 days either side, work from the Pune office, confidentiality of source code, no non-compete after leaving." },
];
const words = (s: string) => s.toLowerCase().replace(/[^a-z0-9\u0900-\u097f.]+/g, " ").trim();
// "Unknown template" and similar server words, said so a user knows what to do
const plain = (m: string) =>
  /unknown template/i.test(m) ? "Choose the document type first, then try again."
    : /not analysed yet/i.test(m) ? "The record you chose is still being read. Wait until it shows as done in Document Intelligence, or choose none."
      : m;

/** The Drafting Assistant (mode "court") and Agreements (mode "agreements"): one engine, two sections. */
export function DraftingWorkspace({ mode }: { mode: "court" | "agreements" }) {
  const agreementsOnly = mode === "agreements";
  const me = useAuth().user;
  const personal = !!me?.features.includes("personal");  // an individual: the everyday agreements only
  const student = me?.workspace?.type === "student";
  const [templates, setTemplates] = useState<Template[]>([]);
  const [docs, setDocs] = useState<Doc[]>([]);
  const [cases, setCases] = useState<Case[]>([]);
  const [forum, setForum] = useState<Forum>("DISTRICT");
  const [lang, setLang] = useState<Lang>("en");
  const [aiUsed, setAiUsed] = useState(false);
  const [blanking, setBlanking] = useState(false);
  const [form, setForm] = useState({ template: "", case_id: "", document_id: "", impugned_order: "", facts: "", statutes: "" });
  const [tribunal, setTribunal] = useState("");
  const [details, setDetails] = useState<Record<string, string>>({});  // an agreement's parties, place, date and terms
  const [industries, setIndustries] = useState<{ key: string; label: string; notes: string[] }[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const [flags, setFlags] = useState<LintFlag[]>([]);
  const [disclaimer, setDisclaimer] = useState("");
  const editor = useRef<HTMLTextAreaElement>(null);
  const [kept, setKept] = useState<Set<string>>(new Set());
  const [reviewed, setReviewed] = useState(false);
  const [citesChecked, setCitesChecked] = useState(false);
  const [ready, setReady] = useState<Readiness | null>(null);
  const [checking, setChecking] = useState(false);
  const [hints, setHints] = useState<ArticleHint[] | null>(null);
  const [query, setQuery] = useState("");  // search the formats by name
  const [saved, setSaved] = useState<Saved | null>(null);  // a draft kept in this browser from an earlier visit
  const saveKey = `nyay.draft.${mode}`;

  useEffect(() => {
    // opened from a calculator or a matter: /drafting?format=…&forum=…&tribunal=…&case=…
    const q = new URLSearchParams(typeof window !== "undefined" ? window.location.search : "");
    Promise.all([api<Template[]>("/api/drafting/templates"), api<Case[]>("/api/cases").catch(() => [] as Case[])]).then(([t, cs]) => {
      setCases(cs);
      // only a matter named: draft in its forum and tribunal
      const c = q.get("case") ? cs.find((x) => String(x.id) === q.get("case")) : undefined;
      const names = [...new Set(t.filter((y) => y.court === "TRIBUNAL" && y.tribunal).map((y) => y.tribunal as string))];
      const fromCase = c && !q.get("forum") && !agreementsOnly ? forumOf(levelOf(c)) : null;
      const asked0 = forumOf(q.get("forum") || localStorage.getItem("nyay.lastCourtLevel") || "DISTRICT");
      const f: Forum = agreementsOnly ? "AGREEMENT" : fromCase ?? (asked0 === "AGREEMENT" ? "DISTRICT" : asked0);
      const trib = q.get("tribunal") || (fromCase === "TRIBUNAL" && c ? tribunalOf(c.court_name, names) : null);
      setForum(f);
      if (q.get("case") && !agreementsOnly) setForm((x) => ({ ...x, case_id: q.get("case") as string }));
      // facts handed over by a tool (e.g. the cheque bounce kit) through this tab's storage, not the address bar
      const handed = q.get("facts") === "handover" ? sessionStorage.getItem("nyay.draftFacts") : null;
      if (handed) { setForm((x) => ({ ...x, facts: handed.slice(0, 6000) })); sessionStorage.removeItem("nyay.draftFacts"); }
      setTemplates(t);
      const asked = t.find((y) => y.id === q.get("format") && y.court === f && (!trib || y.tribunal === trib));
      const first = asked ?? t.find((y) => y.court === f && (f !== "TRIBUNAL" || !trib || y.tribunal === trib));
      if (first?.tribunal) setTribunal(first.tribunal);
      setForm((x) => ({ ...x, template: asked?.id || first?.id || x.template || t[0]?.id || "" }));
      try {
        const s = JSON.parse(localStorage.getItem(saveKey) || "null") as Saved | null;
        if (s?.draft?.trim()) setSaved(s);
      } catch { /* nothing kept */ }
    }).catch((e) => setError(e.message));
    api<Doc[]>("/api/documents").then((d) => setDocs(d.filter((x) => x.status === "done"))).catch(() => {});
    if (agreementsOnly) api<{ key: string; label: string; notes: string[] }[]>("/api/drafting/industries").then(setIndustries).catch(() => {});
  }, [agreementsOnly, saveKey]);

  // a format can be listed for more than one forum (caveat, condonation of delay, appeals): prefer the current forum's entry
  const tpl = templates.find((t) => t.id === form.template && t.court === forum) ?? templates.find((t) => t.id === form.template);
  const tribunals = [...new Set(templates.filter((t) => t.court === "TRIBUNAL" && t.tribunal).map((t) => t.tribunal as string))];
  const shown = templates.filter((t) => t.court === forum && (forum !== "TRIBUNAL" || t.tribunal === tribunal));
  const groups = [...new Set(shown.map((t) => t.group))];
  const hindi = lang === "hi" && !!tpl?.languages.includes("hi");
  const tplLabel = tpl ? (hindi ? tpl.label_hi : tpl.label) : "Draft";
  const agreement = forum === "AGREEMENT";
  const pack = agreement ? industries.find((i) => i.label === (details.industry ?? "").trim()) : undefined;
  const shownDetails = () => Object.fromEntries(Object.entries(details).filter(([k, v]) => v.trim() && tpl?.fields?.some((x) => x.key === k)));

  // the draft is kept in this browser a second after each change, and on the server (My drafts) three seconds after;
  // closing the tab before the server has it asks first
  const [logId, setLogId] = useState<number | null>(null);
  const [draftId, setDraftId] = useState<number | null>(null);
  const [saveState, setSaveState] = useState<"" | "saving" | "saved" | "error">("");
  const [savedAt, setSavedAt] = useState<string | null>(null);
  const [myDrafts, setMyDrafts] = useState<DraftRow[]>([]);
  const saving = useRef(false);
  useEffect(() => {
    if (!draft.trim()) return;
    const id = setTimeout(() => {
      const s: Saved = { at: Date.now(), forum, tribunal, lang, template: form.template, label: tplLabel, draft, aiUsed, disclaimer,
        logId, form, details, draftId };
      try { localStorage.setItem(saveKey, JSON.stringify(s)); } catch { /* storage full: nothing to do */ }
    }, 1000);
    return () => clearTimeout(id);
  }, [draft, forum, tribunal, lang, form, details, aiUsed, disclaimer, logId, tplLabel, saveKey, draftId]);
  useEffect(() => {
    if (!draft.trim()) return;
    const id = setTimeout(async () => {
      if (saving.current) return;
      saving.current = true; setSaveState("saving");
      const body = { mode, title: tplLabel + (form.case_id ? ` – ${cases.find((c) => String(c.id) === form.case_id)?.title ?? ""}` : ""),
        template: form.template, case_id: form.case_id ? Number(form.case_id) : null, text: draft,
        state: { forum, tribunal, lang, aiUsed, disclaimer, logId, form, details } };
      try {
        const r = await api<DraftRow>(draftId ? `/api/drafting/drafts/${draftId}` : "/api/drafting/drafts", { method: draftId ? "PUT" : "POST", json: body });
        setDraftId(r.id); setSavedAt(r.updated_at); setSaveState("saved");
        setMyDrafts((l) => [r, ...l.filter((x) => x.id !== r.id)]);
      } catch { setSaveState("error"); }
      saving.current = false;
    }, 3000);
    return () => clearTimeout(id);
  }, [draft, forum, tribunal, lang, form, details, aiUsed, disclaimer, logId, tplLabel, draftId, mode, cases]);
  useEffect(() => {
    if (!draft.trim() || saveState === "saved") return;
    const warn = (e: BeforeUnloadEvent) => { e.preventDefault(); };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [draft, saveState]);
  useEffect(() => {
    api<DraftRow[]>(`/api/drafting/drafts?mode=${mode}`).then(setMyDrafts).catch(() => {});
  }, [mode]);

  function restore(s: Saved) {
    setForum(s.forum); setTribunal(s.tribunal); setLang(s.lang);
    setForm((x) => ({ ...x, ...s.form, template: s.template }));
    setDetails(s.details || {});
    loadText(s.draft, [], s.disclaimer || BLANK_NOTE, s.aiUsed, s.logId);
    setDraftId(s.draftId ?? null);
    setSaved(null);
    api<LintFlag[]>("/api/drafting/lint", { method: "POST", json: { text: s.draft } }).then(setFlags).catch(() => {});
  }

  function discard() {
    try { localStorage.removeItem(saveKey); } catch { /* ignore */ }
    setSaved(null);
  }

  async function openDraft(id: number) {
    if (draft && id !== draftId && saveState !== "saved" && !confirm("Open the other draft? The changes here are not saved yet.")) return;
    try {
      const d = await api<DraftRow & { text: string; state: Partial<Saved> & { form?: Record<string, string> } }>(`/api/drafting/drafts/${id}`);
      const st = d.state || {};
      restore({ at: 0, forum: (st.forum as Forum) || forum, tribunal: st.tribunal || "", lang: (st.lang as Lang) || "en",
        template: d.template, label: d.title, draft: d.text, aiUsed: !!st.aiUsed, disclaimer: st.disclaimer || "",
        logId: st.logId ?? null, form: st.form || {}, details: st.details || {}, draftId: d.id });
      setSavedAt(d.updated_at); setSaveState("saved");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) { setError(plain((e as Error).message)); }
  }

  async function deleteDraft(id: number) {
    if (!confirm("Delete this draft? This cannot be undone.")) return;
    try {
      await api(`/api/drafting/drafts/${id}`, { method: "DELETE" });
      setMyDrafts((l) => l.filter((x) => x.id !== id));
      if (id === draftId) { setDraftId(null); setSaveState(""); }
    } catch (e) { setError(plain((e as Error).message)); }
  }

  function newDraft() {
    if (draft && saveState !== "saved" && !confirm("Start a new draft? The changes here are not saved yet.")) return;
    loadText("", [], "", false, null);
    setDraftId(null); setSaveState(""); setSavedAt(null);
    try { localStorage.removeItem(saveKey); } catch { /* ignore */ }
  }

  // search every format of this section by name, group or tribunal ("bail", "138", "eviction", "NCLT")
  const found = (() => {
    const q = words(query);
    if (q.length < 2) return [];
    const parts = q.split(" ");
    const pool = templates.filter((t) => (agreementsOnly ? t.court === "AGREEMENT" : t.court !== "AGREEMENT"));
    const seen = new Set<string>();
    return pool.filter((t) => {
      const hay = words(`${t.label} ${t.label_hi} ${t.group} ${t.tribunal ?? ""} ${FORUMS.find((f) => f.key === t.court)?.label ?? ""}`);
      const k = `${t.id}|${t.court}|${t.tribunal ?? ""}`;
      if (seen.has(k) || !parts.every((p) => hay.includes(p))) return false;
      seen.add(k);
      return true;
    }).slice(0, 12);
  })();

  function pickFound(t: Template) {
    setForum(t.court);
    if (t.court === "TRIBUNAL" && t.tribunal) setTribunal(t.tribunal);
    setForm((x) => ({ ...x, template: t.id }));
    setQuery("");
  }

  function pickForum(f: Forum, trib?: string) {
    setForum(f);
    if (f === "TRIBUNAL") {
      const t = trib || tribunal || tribunals[0] || "";
      setTribunal(t);
      setForm((x) => ({ ...x, template: templates.some((y) => y.id === x.template && y.court === f && y.tribunal === t) ? x.template
        : templates.find((y) => y.court === f && y.tribunal === t)?.id ?? "" }));
      return;
    }
    if (!templates.some((t) => t.id === form.template && t.court === f)) setForm((x) => ({ ...x, template: templates.find((t) => t.court === f)?.id ?? "" }));
  }

  function pickTribunal(t: string) {
    setTribunal(t);
    setForm((x) => ({ ...x, template: templates.find((y) => y.court === "TRIBUNAL" && y.tribunal === t)?.id ?? "" }));
  }

  function pickCase(id: string) {
    setForm((x) => ({ ...x, case_id: id }));
    const c = cases.find((x) => String(x.id) === id);
    if (c) { const f = forumOf(levelOf(c)); pickForum(f, f === "TRIBUNAL" ? tribunalOf(c.court_name, tribunals) : undefined); }
  }

  function loadText(text: string, f: LintFlag[], note: string, ai: boolean, log: number | null) {
    setDraft(text); setFlags(f); setDisclaimer(note); setAiUsed(ai); setLogId(log); setDraftId(null); setSaveState("");
    setKept(new Set()); setReviewed(false); setCitesChecked(false); setReady(null); setHints(null);
  }

  async function blankFormat() {
    if (draft && !confirm("Replace the text in the editor with the standard format?")) return;
    setBlanking(true); setError(null);
    try {
      const q = new URLSearchParams({ lang: hindi ? "hi" : "en" });
      if (form.case_id) q.set("case_id", form.case_id);
      if (agreement) q.set("details", JSON.stringify(shownDetails()));
      const r = await api<{ text: string; flags: LintFlag[] }>(`/api/drafting/format/${form.template}?${q}`);
      loadText(r.text, r.flags, BLANK_NOTE, false, null);
    } catch (e) { setError(plain((e as Error).message)); }
    setBlanking(false);
  }

  async function generate() {
    if (!tpl) { setError("Choose the document type first."); return; }
    setLoading(true); setError(null);
    try {
      const r = await api<DraftRes>("/api/drafting/generate", {
        method: "POST",
        json: { ...form, language: hindi ? "hi" : "en", document_id: form.document_id ? Number(form.document_id) : null,
                case_id: form.case_id ? Number(form.case_id) : null, details: agreement ? shownDetails() : {} },
      });
      loadText(r.draft, r.flags, r.disclaimer, true, r.ai_log_id ?? null);
    } catch (e) { setError(plain((e as Error).message)); }
    setLoading(false);
  }

  async function recheck() {
    setFlags(await api<LintFlag[]>("/api/drafting/lint", { method: "POST", json: { text: draft } }));
    setReady(null);
  }

  const gate = () => ({ text: draft, acknowledged: [...kept], reviewed, citations_checked: citesChecked });

  async function checkReady() {
    setChecking(true); setError(null);
    try { setReady(await api<Readiness>("/api/drafting/readiness", { method: "POST", json: gate() })); }
    catch (e) { setError(plain((e as Error).message)); }
    setChecking(false);
  }

  async function exportFile(fmt: "docx" | "pdf") {
    setError(null);
    try {
      const r = await postDownload<{ ready: boolean }>("/api/drafting/export", { ...gate(), title: tplLabel, ai_log_id: logId, template: form.template, fmt }, `${tplLabel}.${fmt}`);
      if (r && !r.ready) checkReady();
    } catch (e) { setError(plain((e as Error).message)); }
  }

  async function suggestArticles() {
    try { setHints(await api<ArticleHint[]>("/api/drafting/articles", { method: "POST", json: { text: `${form.facts}\n${form.impugned_order}\n${draft}` } })); }
    catch (e) { setError(plain((e as Error).message)); }
  }

  return (
    <>
      {agreementsOnly && personal
        ? <PageHeader title="Agreements & deeds" subtitle="The deeds a person signs: rent agreement, leave and licence, power of attorney, agreement to sell, gift deed, loan and settlement. Fill the basic details and take the free standard format or an AI first draft. Have it checked by an advocate before you sign, and pay the stamp duty."
            actions={<Link href="/advocates" className="inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm font-medium text-ink hover:bg-surface-2">Find an advocate</Link>} />
        : agreementsOnly
        ? <PageHeader title="Agreement Drafting" subtitle="Agreements a business signs, drafted under Indian law: employment, NDAs, IP, distribution, supply, services, software and premises. Fill the basic details, then take the free standard format or an AI first draft; every draft is editable and non-binding."
            actions={<Link href="/agreement-review" className="inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm font-medium text-ink hover:bg-surface-2"><FileCheck2 className="h-4 w-4" />Review an agreement</Link>} />
        : <PageHeader title="Drafting Assistant" subtitle="Formats for district courts, tribunals, High Courts and the Supreme Court, in English and Hindi. Start from a free standard format or an AI first draft; every draft is editable and non-binding." />}

      {saved && !draft && (
        <div className="mb-6">
          <Alert tone="info">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <span>You have an unfinished draft from {new Date(saved.at).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" })}: <b>{saved.label}</b>. It was kept in this browser.</span>
              <span className="flex gap-2">
                <Button onClick={() => restore(saved)}>Continue it</Button>
                <Button variant="secondary" onClick={discard}>Discard</Button>
              </span>
            </div>
          </Alert>
        </div>
      )}
      <div className="grid gap-6 xl:grid-cols-[24rem_1fr]">
        <div className="space-y-6">
          <Card title="Draft inputs">
            <div className="space-y-3">
              <div>
                <Label hint="type a few words">{agreementsOnly ? "Find an agreement" : "Find a format"}</Label>
                <Input value={query} onChange={(e) => setQuery(e.target.value)}
                  placeholder={agreementsOnly ? "e.g. NDA, employment, distributor, leave and licence" : "e.g. bail, 138, eviction, writ, NCLT, caveat"} />
                {words(query).length >= 2 && (
                  found.length ? (
                    <ul className="mt-1.5 max-h-72 overflow-y-auto rounded-lg border border-line">
                      {found.map((t) => (
                        <li key={`${t.id}|${t.court}|${t.tribunal ?? ""}`}>
                          <button type="button" onClick={() => pickFound(t)} className="block w-full px-3 py-2 text-left text-sm hover:bg-surface-2">
                            <span className="text-ink">{t.label}</span>
                            <span className="block text-xs text-muted">{agreementsOnly ? t.group : `${t.tribunal || FORUMS.find((f) => f.key === t.court)?.label} · ${t.group}`}</span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  ) : <p className="mt-1 text-xs text-muted">No format matches. Try another word, or choose from the list below.</p>
                )}
              </div>
              {cases.length > 0 && !agreementsOnly && (
                <div>
                  <Label hint="optional">Matter</Label>
                  <Select value={form.case_id} onChange={(e) => pickCase(e.target.value)}>
                    <option value="">— none —</option>
                    {cases.map((c) => <option key={c.id} value={c.id}>{c.title}{c.court_name ? ` · ${c.court_name}` : ""}</option>)}
                  </Select>
                  <p className="mt-1 text-xs text-muted">Fills the court name and place in the format.</p>
                </div>
              )}
              {!agreementsOnly && <div>
                <Label>Court</Label>
                <div className="grid grid-cols-4 gap-1 rounded-lg border border-line p-1">
                  {FORUMS.map((f) => (
                    <button key={f.key} type="button" onClick={() => pickForum(f.key)}
                      className={`rounded-md px-2 py-1.5 text-xs font-medium ${forum === f.key ? "bg-brand text-white" : "text-ink-2 hover:bg-surface-2"}`}>{f.label}</button>
                  ))}
                </div>
              </div>}
              {forum === "TRIBUNAL" && (
                <div>
                  <Label>Tribunal / commission</Label>
                  <Select value={tribunal} onChange={(e) => pickTribunal(e.target.value)}>
                    {tribunals.map((t) => <option key={t} value={t}>{t}</option>)}
                  </Select>
                  <p className="mt-1 text-xs text-muted">Formats for {tribunals.length} tribunals and commissions.</p>
                </div>
              )}
              <div>
                <Label>{agreementsOnly ? "Agreement" : "Document type"}</Label>
                <Select value={form.template} onChange={(e) => setForm({ ...form, template: e.target.value })}>
                  {groups.map((g) => (
                    <optgroup key={g} label={g}>
                      {shown.filter((t) => t.group === g).map((t) => <option key={t.id} value={t.id}>{t.label}</option>)}
                    </optgroup>
                  ))}
                </Select>
                {tpl && (!!tpl.limitation?.length || !!tpl.fees?.length) && (
                  <p className="mt-1.5 text-xs text-muted">
                    {!!tpl.limitation?.length && <Link href={`/compliance?limit=${tpl.limitation[0]}`} className="font-medium text-brand underline-offset-2 hover:underline">Check limitation</Link>}
                    {!!tpl.limitation?.length && !!tpl.fees?.length && " · "}
                    {!!tpl.fees?.length && <Link href={`/compliance?fee=${tpl.fees[0]}#court-fee`} className="font-medium text-brand underline-offset-2 hover:underline">Work out the court fee</Link>}
                  </p>
                )}
              </div>
              {agreement && tpl?.fields && (
                <div className="space-y-2.5 rounded-lg border border-line p-3">
                  <div className="text-xs font-medium text-ink">Basic details</div>
                  <p className="-mt-1.5 text-xs text-muted">Fill what you know: every detail goes into the clauses where it belongs, and anything left blank stays as [TO BE FILLED]. The standard format is a complete agreement; only the commercial terms are left for you.</p>
                  {tpl.fields.map((x) => (
                    <div key={x.key}>
                      <Label>{hindi && x.label_hi ? <>{x.label_hi} <span className="font-normal text-muted">({x.label})</span></> : x.label}</Label>
                      {x.key === "place" ? (
                        <PlacePicker key={tpl.id} value={details.place ?? ""} onChange={(v) => setDetails((d) => ({ ...d, place: v }))} />
                      ) : x.list === "industries" ? (
                        <IndustrySelect key={tpl.id} value={details[x.key] ?? ""} packs={industries} onChange={(v) => setDetails((d) => ({ ...d, [x.key]: v }))} />
                      ) : x.key.endsWith("_details") ? (
                        <Textarea value={details[x.key] ?? ""} onChange={(e) => setDetails({ ...details, [x.key]: e.target.value })} placeholder={x.hint} className="min-h-16" />
                      ) : (
                        <Input value={details[x.key] ?? ""} onChange={(e) => setDetails({ ...details, [x.key]: e.target.value })} placeholder={x.hint} />
                      )}
                      {x.key === "place" && <p className="mt-1 text-xs text-muted">Stamp duty follows the State where the agreement is signed.</p>}
                      {x.list === "industries" && <p className="mt-1 text-xs text-muted">{pack ? `${pack.label}: its clauses are added to the AI draft and its checks shown below.` : "The first group adds sector clauses and checks; other industries are named in the draft."}</p>}
                    </div>
                  ))}
                </div>
              )}
              {tpl?.languages.includes("hi") && (
                <div>
                  <Label>Language</Label>
                  <div className="grid grid-cols-2 gap-1 rounded-lg border border-line p-1">
                    {([["en", "English"], ["hi", "हिंदी"]] as const).map(([k, l]) => (
                      <button key={k} type="button" onClick={() => setLang(k)}
                        className={`rounded-md px-2 py-1.5 text-xs font-medium ${lang === k ? "bg-brand text-white" : "text-ink-2 hover:bg-surface-2"}`}>{l}</button>
                    ))}
                  </div>
                </div>
              )}
              {tpl && (tpl.court !== "SC" || tpl.notes.en.length > 0) && (
                <div className="rounded-lg border border-line bg-surface-2/50 p-3">
                  <div className="text-xs font-medium text-ink">Way 1 · Fill it yourself</div>
                  <p className="mt-0.5 text-xs text-muted">The standard format with every heading, to complete in the editor. Free, no AI.</p>
                  <Button variant="secondary" className="mt-2 w-full" onClick={blankFormat} loading={blanking}>
                    <FileText className="h-4 w-4" />Open the standard format
                  </Button>
                </div>
              )}
              <div className="pt-1 text-xs font-medium text-ink">Way 2 · AI first draft from your facts</div>
              <div>
                <Label hint={agreementsOnly ? "optional: a term sheet or earlier draft" : "optional"}>{agreementsOnly ? "Uploaded document" : "Case record (uploaded)"}</Label>
                <Select value={form.document_id} onChange={(e) => setForm({ ...form, document_id: e.target.value })}>
                  <option value="">— none —</option>
                  {docs.map((d) => <option key={d.id} value={d.id}>{d.filename}</option>)}
                </Select>
                <p className="mt-1 text-xs text-muted">
                  {docs.length ? "Only the dates and issues read from it are used, not the whole record. " : "No record uploaded yet. "}
                  <Link href="/documents" className="font-medium text-brand underline-offset-2 hover:underline">Upload a record</Link>
                </p>
              </div>
              {(forum === "HC" || forum === "SC") && <div><Label>Impugned order</Label><Input value={form.impugned_order} onChange={(e) => setForm({ ...form, impugned_order: e.target.value })} placeholder="Final judgment dated … passed by the … in …" /></div>}
              {student && (
                <button type="button" className="text-xs font-medium text-brand underline-offset-2 hover:underline"
                  onClick={() => setForm((x) => ({ ...x, facts: (PRACTICE.find((p) => p.match.test(x.template)) ?? PRACTICE[agreement ? 4 : 0]).facts }))}>
                  Use a practice case (made-up facts, for learning)
                </button>
              )}
              <div><Label>{agreement ? "Other agreed terms" : "Additional facts"}</Label><Textarea value={form.facts} onChange={(e) => setForm({ ...form, facts: e.target.value })} className="min-h-28"
                placeholder={agreement ? "e.g. exclusivity, liability cap, arbitration seat, special clauses the parties want" : undefined} /></div>
              <div><Label hint="if known">Statutes</Label><Input value={form.statutes} onChange={(e) => setForm({ ...form, statutes: e.target.value })} placeholder="e.g. Land Acquisition Act, 1894 – s. 4, 6" /></div>
              {error && <Alert tone="bad">{error}</Alert>}
              <Button className="w-full" onClick={generate} loading={loading} disabled={!tpl}><PenLine className="h-4 w-4" />Generate AI first draft</Button>
              {loading && <p className="text-center text-xs text-muted">Drafting with the smart model — this can take a minute.</p>}
            </div>
          </Card>
          {myDrafts.length > 0 && (
            <Card title={`My drafts (${myDrafts.length})`}>
              <ul className="max-h-72 space-y-1 overflow-y-auto">
                {myDrafts.slice(0, 50).map((d) => (
                  <li key={d.id} className={`flex items-start justify-between gap-2 rounded-md px-2 py-1.5 ${d.id === draftId ? "bg-surface-2" : "hover:bg-surface-2"}`}>
                    <button type="button" onClick={() => openDraft(d.id)} className="min-w-0 flex-1 text-left">
                      <span className="block truncate text-sm text-ink">{d.title}</span>
                      <span className="block text-xs text-muted">{when(d.updated_at)}{d.id === draftId ? " · open now" : ""}</span>
                    </button>
                    <button type="button" onClick={() => deleteDraft(d.id)} className="shrink-0 text-xs text-muted hover:text-bad-ink" title="Delete this draft">Delete</button>
                  </li>
                ))}
              </ul>
              <p className="mt-2 text-[11px] text-muted">Saved on Nyay Apex as you write; only you can see them. Open them from any device.</p>
            </Card>
          )}
          {tpl && (
            <Card title="Structure">
              <ol className="space-y-1.5 text-xs text-ink-2">{(hindi ? tpl.sections_hi : tpl.sections).map((s, i) => <li key={i} className="flex gap-2"><span className="text-muted">{i + 1}.</span>{s}</li>)}</ol>
            </Card>
          )}
          {agreement && tpl && <StampDutyCard place={details.place ?? ""} template={tpl.id} />}
          {agreement && tpl && <ExecutionCard place={details.place ?? ""} template={tpl.id} />}
          {agreement && <AgreementDates agreement={tpl ? [tplLabel, details.p2].filter(Boolean).join(" with ") : ""} draftId={draftId} />}
          {tpl && tpl.notes[hindi ? "hi" : "en"].length > 0 && (
            <Card title={<span className="flex items-center gap-2"><ClipboardList className="h-4 w-4 text-muted" />{hindi ? (agreement ? "हस्ताक्षर से पहले जाँचें" : "दाखिल करने से पहले जाँचें") : agreement ? "Check before signing" : "Check before filing"}</span>}>
              <ul className="list-disc space-y-1.5 pl-4 text-xs text-ink-2">{tpl.notes[hindi ? "hi" : "en"].map((n, i) => <li key={i}>{n}</li>)}</ul>
              {pack && <>
                <div className="mt-3 text-xs font-medium text-ink">{pack.label}</div>
                <ul className="mt-1 list-disc space-y-1.5 pl-4 text-xs text-ink-2">{pack.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
              </>}
              <p className="mt-3 text-[11px] text-muted">Practice checklist, not legal advice. Verify each point against the current statute {agreement ? "and the State's stamp and registration law" : <>and your court&apos;s rules</>}.</p>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          {draft ? (
            <>
              <Card title={<span className="flex items-center gap-2">Draft {aiUsed ? <AiLabel /> : <Badge>Standard format</Badge>}
                  <span className="text-xs font-normal text-muted">{saveState === "saving" ? "Saving…" : saveState === "saved" ? `Saved in My drafts${savedAt ? " · " + when(savedAt) : ""}` : saveState === "error" ? "Not saved to the server (kept in this browser)" : ""}</span></span>}
                actions={<div className="flex gap-1">
                  <Button variant="ghost" onClick={newDraft} title="Start a new draft">New</Button>
                  <Button variant="ghost" onClick={recheck} title="Re-check risks"><RefreshCw className="h-4 w-4" /></Button>
                  <Button variant="ghost" onClick={() => exportFile("docx")} title="Download as Word, to edit"><Download className="h-4 w-4" />Word</Button>
                  <Button variant="ghost" onClick={() => exportFile("pdf")} title="Download as PDF, to print or send"><FileDown className="h-4 w-4" />PDF</Button>
                </div>}>
                <Alert tone={aiUsed ? "warn" : "info"}>{disclaimer}</Alert>
                {!ready?.ready && <p className="mt-2 text-xs text-muted">Downloads are marked “{agreement ? "Draft for review – not for signature" : "DRAFT – NOT FILING-READY"}” until you tick the two boxes in <b>{agreement ? "Ready to sign?" : "Filing-ready?"}</b> below and press Check.</p>}
                <textarea ref={editor} value={draft} onChange={(e) => { setDraft(e.target.value); setReady(null); }}
                  className="prose-draft mt-4 h-[36rem] w-full resize-y rounded-lg border border-line bg-surface p-5 text-ink focus:border-brand focus:outline-none" />
                <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
                  {aiUsed ? <ReportAI feature="drafting" excerpt={draft.slice(0, 4000)} logId={logId} /> : <span />}
                  {!agreement && <Link href="/compliance" className="inline-flex items-center gap-2 text-sm font-medium text-brand dark:text-accent"><ShieldCheck className="h-4 w-4" />Run registry compliance before filing</Link>}
                </div>
              </Card>

              <FillBlanks draft={draft} onChange={(t) => { setDraft(t); setReady(null); }} />

              {agreement && tpl && (
                <AgreementCheckCard template={tpl.id} draft={draft} details={details}
                  onDraft={(t, note, log) => { if (note) { const keep = draftId; loadText(t, [], note, true, log ?? null); setDraftId(keep); } else { setDraft(t); setReady(null); } }} />
              )}
              {agreement && <CompareVersions current={draft} />}

              <Card title={<span className="flex items-center gap-2"><AlertTriangle className="h-4 w-4 text-warn-ink" />Risk &amp; ambiguity flags ({flags.length})</span>} pad={false}>
                {flags.length ? (
                  <ul className="divide-y divide-line">
                    {flags.map((f, i) => (
                      <li key={i} className="px-5 py-3">
                        <div className="flex flex-wrap items-center gap-2"><Badge tone="warn">{f.risk}</Badge><span className="text-xs text-muted">line {f.line}</span>
                          {f.risk !== "Placeholder left in draft" && (
                            <label className="ml-auto flex items-center gap-1.5 text-xs text-ink-2">
                              <input type="checkbox" checked={kept.has(flagKey(f))} onChange={(e) => { const n = new Set(kept); if (e.target.checked) n.add(flagKey(f)); else n.delete(flagKey(f)); setKept(n); setReady(null); }} />
                              Keep as written
                            </label>
                          )}</div>
                        <p className="mt-1.5 text-sm text-ink">
                          {f.sentence.split(f.match).map((part, j, arr) => (
                            <span key={j}>{part}{j < arr.length - 1 && <mark className="rounded bg-warn/30 px-0.5 text-ink">{f.match}</mark>}</span>
                          ))}
                        </p>
                        <p className="mt-1 text-xs text-ink-2">→ {f.fix}</p>
                      </li>
                    ))}
                  </ul>
                ) : <Empty icon={ShieldCheck} title="No risky language detected" />}
              </Card>

              <DraftCitations draft={draft} setDraft={setDraft} editor={editor} />

              {!agreement && <Card title={<span className="flex items-center gap-2"><Landmark className="h-4 w-4 text-muted" />Constitutional Articles to consider</span>}
                actions={<Button variant="secondary" onClick={suggestArticles}>{hints ? "Refresh" : "Suggest"}</Button>}>
                {hints === null ? <p className="text-sm text-ink-2">Reads the facts and the draft for words that usually engage an Article (zero AI cost). Suggestions only — you judge relevance.</p>
                  : hints.length ? (
                    <ul className="divide-y divide-line">
                      {hints.map((h) => (
                        <li key={h.article} className="flex flex-wrap items-baseline gap-2 py-2 text-sm">
                          <span className="w-16 font-semibold text-ink">Art. {h.article}</span>
                          <span className="min-w-0 flex-1 text-ink">{h.title}<span className="block text-xs text-muted">because the text mentions: {h.because.join(", ")}</span></span>
                          {h.already_cited ? <Badge tone="good">already cited</Badge> : <Badge>not cited yet</Badge>}
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-sm text-muted">No Article suggested by these words.</p>}
              </Card>}

              {!agreement && <OldLawCheck text={draft} />}

              <Card title={<span className="flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-muted" />{agreement ? "Ready to sign?" : "Filing-ready?"}</span>}
                actions={<Button onClick={checkReady} loading={checking}>Check</Button>}>
                <div className="space-y-2 text-sm">
                  <label className="flex items-start gap-2 text-ink"><input type="checkbox" className="mt-1" checked={citesChecked} onChange={(e) => { setCitesChecked(e.target.checked); setReady(null); }} />I have checked every authority not found in the library against its report</label>
                  <label className="flex items-start gap-2 text-ink"><input type="checkbox" className="mt-1" checked={reviewed} onChange={(e) => { setReviewed(e.target.checked); setReady(null); }} />{agreement ? (personal ? "I have read the whole agreement and it says what the parties agreed" : "I have read the whole agreement and approve it as the advocate or counsel responsible") : "I have read the whole draft and approve it as the advocate responsible"}</label>
                </div>
                {ready && (
                  <ul className="mt-4 space-y-1.5">
                    {ready.checks.map((c) => (
                      <li key={c.key} className="flex items-start gap-2 text-sm">
                        {c.ok ? <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-good-ink" /> : <Circle className="mt-0.5 h-4 w-4 shrink-0 text-bad-ink" />}
                        <span className={c.ok ? "text-ink-2" : "text-ink"}>{c.label}{c.detail && <span className="block text-xs text-muted">{c.detail}</span>}</span>
                      </li>
                    ))}
                  </ul>
                )}
                {ready && <div className="mt-4"><Alert tone={ready.ready ? "good" : "warn"}>{ready.ready ? (agreement ? "All checks pass. The Word and PDF files carry no draft marking; settle the commercial terms and the stamp duty before signing." : "Filing-ready. The Word and PDF files carry no draft marking; still run Registry Compliance on the final paper-book PDF.") : (agreement ? "Not final yet. Until all checks pass, every page of the Word or PDF file is marked “Draft for review – not for signature”." : "Not filing-ready. Until all checks pass, every page of the Word or PDF file is headed “DRAFT – NOT FILING-READY”.")}</Alert></div>}
                <div className="mt-4 flex flex-wrap gap-2">
                  <Button variant="secondary" onClick={() => exportFile("docx")}><Download className="h-4 w-4" />Download Word</Button>
                  <Button variant="secondary" onClick={() => exportFile("pdf")}><FileDown className="h-4 w-4" />Download PDF</Button>
                </div>
              </Card>
            </>
          ) : (
            <Card><Empty icon={agreementsOnly ? FileSignature : PenLine} title="No draft yet">{agreementsOnly ? "Pick the agreement and fill the basic details. Load the free standard format to complete yourself, or generate an AI first draft of the clauses." : "Pick the court and document type. Load the free standard format to fill in yourself, or give the facts and generate an AI first draft."}</Empty></Card>
          )}
        </div>
      </div>
    </>
  );
}
