"use client";

import { useEffect, useState } from "react";
import { FileText, Languages, Loader2, ScanEye } from "lucide-react";
import { api, download, type DocStats } from "@/lib/api";

type Job = { status: "running" | "done" | "failed"; done?: number; of?: number; error?: string; pages?: number[] };
type Stats = Partial<DocStats> & { translation?: Job; ai_read?: Job };
type D = { id: number; filename: string; status: string; stats?: Stats | null };

const stem = (f: string) => f.replace(/\.[^.]+$/, "");
const SCANNABLE = /\.(pdf|jpe?g|png|tiff?|webp)$/i;
const field = "w-full rounded-md border border-line bg-surface px-2 py-1.5 text-sm";

/** Typed copy in court format, English translation, and AI reading of poor scans, for one uploaded document. */
export function PageTools({ doc }: { doc: D }) {
  const [fresh, setStats] = useState<Stats | null>(null); // newer than doc.stats once a job is started or polled
  const stats: Stats = fresh ?? doc.stats ?? {};
  const [label, setLabel] = useState("");
  const [pages, setPages] = useState("");
  const [original, setOriginal] = useState("photocopy");
  const [trPages, setTrPages] = useState("");
  const [aiPages, setAiPages] = useState((doc.stats?.unread_pages ?? []).join(", "));
  const [msg, setMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const running = stats.translation?.status === "running" || stats.ai_read?.status === "running";

  useEffect(() => {
    if (!running) return;
    const t = setInterval(() => {
      api<D>(`/api/documents/${doc.id}`).then((d) => setStats(d.stats ?? {})).catch(() => {});
    }, 4000);
    return () => clearInterval(t);
  }, [running, doc.id]);

  if (doc.status !== "done") return null;

  const typedCopy = async (fmt: "docx" | "pdf") => {
    setMsg(null);
    setBusy(true);
    const q = new URLSearchParams({ label, pages, original, fmt });
    try {
      await download(`/api/documents/${doc.id}/typed-copy?${q}`, `${stem(doc.filename)} - typed copy.${fmt}`);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Could not prepare the typed copy.");
    } finally {
      setBusy(false);
    }
  };
  const start = async (what: "translate" | "ai-read", p: string) => {
    setMsg(null);
    try {
      const d = await api<D>(`/api/documents/${doc.id}/${what}`, { method: "POST", json: { pages: p } });
      setStats(d.stats ?? {});
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Could not start.");
    }
  };
  const progress = (j?: Job) => (j?.of ? ` (${j.done ?? 0} of ${j.of} pages)` : "");
  const tr = stats.translation;
  const ar = stats.ai_read;

  return (
    <div className="space-y-4 rounded-lg border border-line p-3 text-sm">
      <section className="space-y-2">
        <h3 className="flex items-center gap-2 font-medium"><FileText className="h-4 w-4 text-muted" />Typed copy for filing</h3>
        <p className="text-xs text-muted">A Word or PDF file in court format (A4, Times New Roman 14, 1.5 spacing) from the text read from this document, with the original&apos;s page numbers and a certificate line. Check it against the original before you sign it.</p>
        <div className="grid gap-2 sm:grid-cols-3">
          <input className={field} placeholder="Annexure P-3 (optional)" value={label} onChange={(e) => setLabel(e.target.value)} aria-label="Annexure label" />
          <input className={field} placeholder="Pages, e.g. 1-4, 7 (blank = all)" value={pages} onChange={(e) => setPages(e.target.value)} aria-label="Pages to copy" />
          <select className={field} value={original} onChange={(e) => setOriginal(e.target.value)} aria-label="Copied from">
            <option value="photocopy">Copied from a photocopy</option>
            <option value="original">Copied from the original</option>
            <option value="certified">Copied from a certified copy</option>
          </select>
        </div>
        <div className="flex flex-wrap gap-2">
          <button type="button" disabled={busy} onClick={() => typedCopy("docx")} className="rounded-md bg-brand px-3 py-1.5 text-sm font-medium text-white disabled:opacity-60">
            {busy ? "Preparing…" : "Typed copy (Word)"}
          </button>
          <button type="button" disabled={busy} onClick={() => typedCopy("pdf")} className="rounded-md border border-line px-3 py-1.5 text-sm font-medium disabled:opacity-60">
            Typed copy (PDF)
          </button>
        </div>
      </section>

      <section className="space-y-2 border-t border-line pt-3">
        <h3 className="flex items-center gap-2 font-medium"><Languages className="h-4 w-4 text-muted" />English translation</h3>
        <p className="text-xs text-muted">For a document in Hindi or another Indian language. AI translates it page by page, keeping names, numbers and sections as written; a translator or advocate must check and certify it before filing.</p>
        {tr?.status === "running" ? (
          <p className="flex items-center gap-2 text-ink-2"><Loader2 className="h-4 w-4 animate-spin" />Translating{progress(tr)}…</p>
        ) : (
          <div className="flex flex-wrap items-center gap-2">
            <input className={`${field} max-w-56`} placeholder="Pages (blank = all)" value={trPages} onChange={(e) => setTrPages(e.target.value)} aria-label="Pages to translate" />
            <button type="button" onClick={() => start("translate", trPages)} className="rounded-md border border-line px-3 py-1.5 font-medium">{tr?.status === "done" ? "Translate again" : "Translate to English"}</button>
            {tr?.status === "done" && (
              <>
                <button type="button" onClick={() => download(`/api/documents/${doc.id}/translation`, `${stem(doc.filename)} - English translation.docx`).catch(() => {})}
                  className="font-medium text-brand hover:underline dark:text-accent">Translation (Word)</button>
                <button type="button" onClick={() => download(`/api/documents/${doc.id}/translation?fmt=pdf`, `${stem(doc.filename)} - English translation.pdf`).catch(() => {})}
                  className="font-medium text-brand hover:underline dark:text-accent">Translation (PDF)</button>
              </>
            )}
          </div>
        )}
        {tr?.status === "failed" && <p className="text-xs text-bad-ink">The translation stopped: {tr.error}</p>}
      </section>

      {SCANNABLE.test(doc.filename) && (
        <section className="space-y-2 border-t border-line pt-3">
          <h3 className="flex items-center gap-2 font-medium"><ScanEye className="h-4 w-4 text-muted" />Read poor scans or handwriting with AI</h3>
          <p className="text-xs text-muted">For pages that came out faint, blank or garbled. AI looks at the page image and writes out its text; that text then replaces the OCR text in search, questions and the typed copy.{ar?.pages?.length ? ` Pages already read by AI: ${ar.pages.join(", ")}.` : ""}</p>
          {ar?.status === "running" ? (
            <p className="flex items-center gap-2 text-ink-2"><Loader2 className="h-4 w-4 animate-spin" />Reading{progress(ar)}…</p>
          ) : (
            <div className="flex flex-wrap items-center gap-2">
              <input className={`${field} max-w-56`} placeholder="Pages, e.g. 3-5, 9" value={aiPages} onChange={(e) => setAiPages(e.target.value)} aria-label="Pages to read with AI" />
              <button type="button" disabled={!aiPages.trim()} onClick={() => start("ai-read", aiPages)} className="rounded-md border border-line px-3 py-1.5 font-medium disabled:opacity-50">Read these pages</button>
            </div>
          )}
          {ar?.status === "failed" && <p className="text-xs text-bad-ink">The reading stopped: {ar.error}</p>}
        </section>
      )}
      {msg && <p className="text-xs text-bad-ink">{msg}</p>}
    </div>
  );
}
