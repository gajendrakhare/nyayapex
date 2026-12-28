"use client";

import { Calculator, Landmark } from "lucide-react";
import { useEffect, useState } from "react";
import { Alert, Button, Card, Input, Label } from "@/components/ui";
import { api } from "@/lib/api";

interface Guide { state: string; act: string; url: string; own_act: boolean; note: string; calculator?: string }
interface MhResult { months: number; licence_fees: number; non_refundable: number; interest_on_deposit: number; total: number; duty: number; source: string; text: string; notes: string[] }

const rs = (n: number) => `Rs ${n.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;

/** Stamp duty for an agreement: the State's Stamp Act from the place of signing, and Maharashtra's leave and licence duty. */
export function StampDutyCard({ place, template }: { place: string; template: string }) {
  const [g, setG] = useState<Guide | null>(null);
  const [f, setF] = useState({ months: "11", monthly_fee: "", refundable_deposit: "", non_refundable: "" });
  const [r, setR] = useState<MhResult | null>(null);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    const t = setTimeout(() => {
      if (!place.trim()) { setG(null); return; }
      api<Guide | null>(`/api/drafting/stamp?place=${encodeURIComponent(place)}`).then(setG).catch(() => setG(null));
    }, 400);
    return () => clearTimeout(t);
  }, [place]);

  async function calc() {
    setErr(null); setR(null);
    try {
      setR(await api<MhResult>("/api/drafting/stamp/mh-leave-licence", { method: "POST", json: {
        months: Number(f.months), monthly_fee: Number(f.monthly_fee || 0),
        refundable_deposit: Number(f.refundable_deposit || 0), non_refundable: Number(f.non_refundable || 0) } }));
    } catch (e) { setErr((e as Error).message); }
  }

  const mhLL = g?.calculator === "mh_leave_licence" && template === "agr_leave_licence";
  return (
    <Card title={<span className="flex items-center gap-2"><Landmark className="h-4 w-4 text-muted" />Stamp duty</span>}>
      {!g ? <p className="text-xs text-muted">Write the place of signing (city and State) in the basic details to see which Stamp Act applies.</p> : (
        <div className="space-y-3 text-xs text-ink-2">
          <p><span className="font-medium text-ink">{g.state}:</span> {g.url ? <a href={g.url} target="_blank" rel="noopener noreferrer" className="text-brand underline-offset-2 hover:underline dark:text-accent">{g.act}</a> : g.act}</p>
          <p>{g.note}</p>
          {mhLL && (
            <div className="space-y-2 rounded-lg border border-line p-3">
              <div className="font-medium text-ink">Leave and licence duty, Maharashtra (Schedule I, Article 36A)</div>
              <div className="grid grid-cols-2 gap-2">
                <div><Label>Term (months)</Label><Input type="number" min={1} max={60} value={f.months} onChange={(e) => setF({ ...f, months: e.target.value })} /></div>
                <div><Label>Licence fee a month</Label><Input type="number" min={0} value={f.monthly_fee} onChange={(e) => setF({ ...f, monthly_fee: e.target.value })} /></div>
                <div><Label>Refundable deposit</Label><Input type="number" min={0} value={f.refundable_deposit} onChange={(e) => setF({ ...f, refundable_deposit: e.target.value })} /></div>
                <div><Label>Non-refundable amount</Label><Input type="number" min={0} value={f.non_refundable} onChange={(e) => setF({ ...f, non_refundable: e.target.value })} /></div>
              </div>
              <Button variant="secondary" className="w-full" onClick={calc} disabled={!f.monthly_fee}><Calculator className="h-4 w-4" />Work out the duty</Button>
              {err && <Alert tone="bad">{err}</Alert>}
              {r && (
                <div className="space-y-1.5">
                  <div className="flex justify-between"><span>Licence fees ({r.months} months)</span><span>{rs(r.licence_fees)}</span></div>
                  <div className="flex justify-between"><span>Non-refundable amount</span><span>{rs(r.non_refundable)}</span></div>
                  <div className="flex justify-between"><span>10% a year on the refundable deposit</span><span>{rs(r.interest_on_deposit)}</span></div>
                  <div className="flex justify-between border-t border-line pt-1.5"><span>Total</span><span>{rs(r.total)}</span></div>
                  <div className="flex justify-between text-sm font-semibold text-ink"><span>Stamp duty at 0.25%</span><span>{rs(r.duty)}</span></div>
                  <ul className="list-disc space-y-1 pl-4 text-muted">{r.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
                  <details><summary className="cursor-pointer text-ink">Text of the Article</summary><p className="mt-1 italic">{r.text}</p><p className="mt-1">{r.source}</p></details>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </Card>
  );
}
