"use client";

import { CheckCircle2, PenTool, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { Badge, Card } from "@/components/ui";
import { api } from "@/lib/api";

interface Plan {
  state: string | null;
  esign: { ok: boolean | null; text: string; law: string };
  registration: { need: "yes" | "no" | "depends" | "advised" | "optional" | "file"; text: string; law: string };
  steps: string[];
  note: string;
}

const NEED: Record<Plan["registration"]["need"], { label: string; tone: "bad" | "warn" | "neutral" | "good" }> = {
  yes: { label: "Registration compulsory", tone: "bad" },
  advised: { label: "Registration advised", tone: "warn" },
  depends: { label: "Registration: depends on the terms", tone: "warn" },
  optional: { label: "Registration optional", tone: "neutral" },
  file: { label: "Filing with the Registrar", tone: "warn" },
  no: { label: "No registration needed", tone: "good" },
};

/** How to execute the agreement: stamp, sign (can it be e-signed?), witnesses and registration, from the text of the Acts. */
export function ExecutionCard({ template, place }: { template: string; place: string }) {
  const [p, setP] = useState<Plan | null>(null);
  useEffect(() => {
    const t = setTimeout(() => {
      api<Plan>(`/api/drafting/execution?template=${encodeURIComponent(template)}&place=${encodeURIComponent(place)}`)
        .then(setP).catch(() => setP(null));
    }, 400);
    return () => clearTimeout(t);
  }, [template, place]);
  if (!p) return null;
  const need = NEED[p.registration.need] ?? NEED.no;
  return (
    <Card title={<span className="flex items-center gap-2"><PenTool className="h-4 w-4 text-muted" />Stamp, sign and register</span>}>
      <div className="space-y-3 text-xs text-ink-2">
        <div>
          <div className="flex items-center gap-1.5 font-medium text-ink">
            {p.esign.ok === false ? <XCircle className="h-4 w-4 text-bad-ink" /> : <CheckCircle2 className={p.esign.ok ? "h-4 w-4 text-good-ink" : "h-4 w-4 text-warn-ink"} />}
            {p.esign.ok === false ? "Sign by hand: e-sign not valid" : p.esign.ok ? "Aadhaar eSign / DSC valid" : "E-sign: read the note"}
          </div>
          <p className="mt-1">{p.esign.text}</p>
          <p className="mt-0.5 text-muted">{p.esign.law}</p>
        </div>
        <div>
          <Badge tone={need.tone}>{need.label}{p.state ? ` · ${p.state}` : ""}</Badge>
          <p className="mt-1">{p.registration.text}</p>
          <p className="mt-0.5 text-muted">{p.registration.law}</p>
        </div>
        <div>
          <div className="font-medium text-ink">Steps, in order</div>
          <ol className="mt-1 list-decimal space-y-1.5 pl-4">{p.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
        </div>
        <p className="text-[11px] text-muted">{p.note}</p>
      </div>
    </Card>
  );
}
