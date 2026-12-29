"use client";

import { Camera, ScanLine } from "lucide-react";
import { useRef, useState } from "react";
import { Alert, Button } from "@/components/ui";
import { api } from "@/lib/api";

export type CardFields = Partial<Record<"name" | "state_bar_council" | "bar_enrolment_no" | "enrolment_year" | "aor_code" | "college" |
  "student_id" | "course" | "firm_name" | "designation" | "city" | "phone" | "email", string>>;
interface ScanResult { kind: string; readable: boolean; fields: CardFields }

const KIND: Record<string, string> = {
  bar_council_id: "Bar Council ID card", certificate_of_practice: "Certificate of Practice", enrolment_certificate: "enrolment certificate",
  college_id: "college ID card", visiting_card: "visiting card", other: "document",
};
const LABEL: Record<string, string> = {
  name: "Name", state_bar_council: "Bar Council", bar_enrolment_no: "Enrolment no.", enrolment_year: "Year of enrolment", aor_code: "AOR code",
  college: "College", student_id: "Student ID", course: "Course", firm_name: "Firm / company", designation: "Designation", city: "City",
  phone: "Phone", email: "Email",
};

/** Optional: photograph or upload a card and the form fills itself. Typing the details by hand works exactly as before. */
export function CardScan({ hint, proofBelow, onFields }: { hint: string; proofBelow?: boolean; onFields: (f: CardFields) => string[] }) {
  const camera = useRef<HTMLInputElement>(null);
  const picker = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filled, setFilled] = useState<{ kind: string; keys: string[] } | null>(null);

  async function send(f: File | undefined) {
    if (!f) return;
    setError(null); setFilled(null);
    if (f.size > 8 * 1024 * 1024) { setError("File larger than 8 MB."); return; }
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", f);
      const r = await api<ScanResult>("/api/auth/scan-card", { method: "POST", body: fd });
      if (!r.readable || !Object.keys(r.fields).length) setError("The card could not be read. Take the photo again in good light, flat and filling the frame - or just type the details below.");
      else setFilled({ kind: KIND[r.kind] ?? KIND.other, keys: onFields(r.fields) });
    } catch (e) { setError((e as Error).message); }
    setBusy(false);
    for (const i of [camera, picker]) if (i.current) i.current.value = "";
  }

  return (
    <div className="rounded-xl border border-dashed border-brand/40 bg-brand/[0.03] p-3.5">
      <div className="flex flex-wrap items-center gap-3">
        <ScanLine className="h-5 w-5 shrink-0 text-brand dark:text-accent" />
        <div className="min-w-0 flex-1 text-sm"><b className="text-ink">Fill this form from your card</b>
          <span className="block text-xs text-ink-2">{hint} Optional - you can also type everything below.</span></div>
        <input ref={camera} type="file" accept="image/*" capture="environment" hidden onChange={(e) => send(e.target.files?.[0])} />
        <input ref={picker} type="file" accept=".jpg,.jpeg,.png,.pdf" hidden onChange={(e) => send(e.target.files?.[0])} />
        <div className="flex gap-2">
          <Button type="button" variant="secondary" loading={busy} onClick={() => camera.current?.click()} className="sm:hidden"><Camera className="h-4 w-4" />Scan card</Button>
          <Button type="button" variant="secondary" loading={busy} onClick={() => picker.current?.click()}><ScanLine className="h-4 w-4" />Upload card</Button>
        </div>
      </div>
      {filled && (
        <div className="mt-3"><Alert tone="good"><span>{filled.keys.length
          ? <>Filled from your {filled.kind}: {filled.keys.map((k) => LABEL[k] ?? k).join(", ")}. <b>Please check each one</b> before you continue - the card is read by AI and can be wrong.</>
          : <>Read your {filled.kind}, but those fields were already filled in, so nothing was changed.</>}</span></Alert></div>
      )}
      {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
      <p className="mt-2 text-[11px] text-muted">The picture is used only to read the details and is not saved.{proofBelow && " To send it for verification, use the upload button further down."}</p>
    </div>
  );
}
