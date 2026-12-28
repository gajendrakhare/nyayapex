"use client";

import { AlertTriangle, Download, ScanText } from "lucide-react";
import { download, type DocStats } from "@/lib/api";

export const UPLOAD_ACCEPT = ".pdf,.docx,.txt,.jpg,.jpeg,.png,.tif,.tiff,.webp";

const pagesList = (n: number[]) => (n.length > 8 ? `${n.slice(0, 8).join(", ")} and ${n.length - 8} more` : n.join(", "));

/** For a scanned document: that it was read by OCR, the searchable PDF, and any page whose text could not be read. */
export function ScanInfo({ doc, compact = false }: { doc: { id: number; filename: string; status: string; stats?: Partial<DocStats> | null }; compact?: boolean }) {
  const s = doc.stats;
  if (!s || doc.status !== "done") return null;
  const ocr = s.ocr_page_numbers ?? [];
  const unread = s.unread_pages ?? [];
  if (!ocr.length && !unread.length) return null;
  const pdf = s.searchable_pdf && (
    <button type="button" onClick={() => download(`/api/documents/${doc.id}/searchable`, `${doc.filename.replace(/\.[^.]+$/, "")} (searchable).pdf`).catch(() => {})}
      className="inline-flex items-center gap-1 font-medium text-brand hover:underline dark:text-accent"><Download className="h-3.5 w-3.5" />Searchable PDF</button>
  );
  if (compact) return (
    <span className="inline-flex flex-wrap items-center gap-2 text-xs">
      {ocr.length > 0 && <span className="inline-flex items-center gap-1 rounded bg-surface-2 px-1.5 py-0.5 text-ink-2"><ScanText className="h-3 w-3" />Scan · read by OCR</span>}
      {unread.length > 0 && <span className="inline-flex items-center gap-1 rounded bg-warn/15 px-1.5 py-0.5 text-warn-ink"><AlertTriangle className="h-3 w-3" />{unread.length} page{unread.length > 1 ? "s" : ""} not read</span>}
      {pdf}
    </span>
  );
  return (
    <div className="space-y-1.5 rounded-lg border border-line p-3 text-xs text-ink-2">
      {ocr.length > 0 && (
        <p className="flex flex-wrap items-center gap-2"><ScanText className="h-4 w-4 text-muted" />
          <span>Scanned pages read by OCR{s.ocr_langs ? ` (${s.ocr_langs.split("+").map((l) => ({ eng: "English", hin: "Hindi", mar: "Marathi" } as Record<string, string>)[l] ?? l).join(", ")})` : ""}: {pagesList(ocr)}. Check names, figures and dates against the original.</span>
          {pdf}
        </p>
      )}
      {unread.length > 0 && (
        <p className="flex items-start gap-2 text-warn-ink"><AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>No text could be read on page{unread.length > 1 ? "s" : ""} {pagesList(unread)} (blank, or a scan too faint to read). {s.ocr_available === false ? "Text recognition is not set up on the server yet." : "Upload a clearer scan of these pages if they matter."}</span>
        </p>
      )}
    </div>
  );
}
