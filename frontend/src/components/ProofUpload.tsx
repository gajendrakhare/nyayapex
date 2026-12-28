"use client";

import { CheckCircle2, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { Alert, Button } from "@/components/ui";
import { api, type Me } from "@/lib/api";
import type { Proof } from "@/lib/professional";

/** Bar Council ID card / Certificate of Practice, or college ID: seen only by the Nyay Apex team that verifies accounts. */
export function ProofUpload({ proof, label, onUploaded }: { proof?: Proof | null; label: string; onUploaded: (me: Me) => void }) {
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function send(f: File | undefined) {
    if (!f) return;
    setError(null);
    if (f.size > 5 * 1024 * 1024) { setError("File larger than 5 MB."); return; }
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", f);
      onUploaded(await api<Me>("/api/auth/verification-proof", { method: "POST", body: fd }));
    } catch (e) { setError((e as Error).message); }
    setBusy(false);
    if (input.current) input.current.value = "";
  }

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center gap-3">
        <input ref={input} type="file" accept=".pdf,.jpg,.jpeg,.png" hidden onChange={(e) => send(e.target.files?.[0])} />
        <Button type="button" variant="secondary" loading={busy} onClick={() => input.current?.click()}>
          <Upload className="h-4 w-4" />{proof ? "Replace document" : label}
        </Button>
        {proof && <span className="flex items-center gap-1.5 text-xs text-ink-2"><CheckCircle2 className="h-4 w-4 text-good-ink" />{proof.filename}</span>}
      </div>
      <p className="text-xs text-muted">PDF, JPG or PNG, up to 5 MB. Only the Nyay Apex verification team sees it.</p>
      {error && <Alert tone="bad">{error}</Alert>}
    </div>
  );
}
