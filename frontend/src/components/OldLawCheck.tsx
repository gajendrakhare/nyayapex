"use client";

import { History } from "lucide-react";
import { useState } from "react";
import { Badge, Button, Card, Input, Label, Select } from "@/components/ui";
import { api } from "@/lib/api";

type Counterpart = { code: string; section: string | null; ref: string; title: string; relation: string; official: boolean; needs_check: boolean };
type Item = { code: string; number: string; old: boolean; verdict: "ok" | "wrong" | "check"; note: string; counterparts: Counterpart[] };
type Result = { items: Item[]; wrong: number; old: number; source: string };

const NAMES: Record<string, string> = { IPC: "IPC", CRPC: "CrPC", IEA: "Evidence Act", BNS: "BNS", BNSS: "BNSS", BSA: "BSA" };

/** IPC / CrPC / Evidence Act sections in the draft, with the BNS / BNSS / BSA section each became, and which one to cite. */
export function OldLawCheck({ text }: { text: string }) {
  const [date, setDate] = useState("");
  const [pending, setPending] = useState("");
  const [res, setRes] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setBusy(true); setError(null);
    try {
      setRes(await api<Result>("/api/law/old-law-check", { method: "POST", json: {
        text, offence_date: date || null, pending_before: pending === "" ? null : pending === "yes" } }));
    } catch (e) { setError(e instanceof Error ? e.message : "Check failed."); }
    finally { setBusy(false); }
  }

  return (
    <Card title={<span className="flex items-center gap-2"><History className="h-4 w-4 text-muted" />Old or new criminal law?</span>}
      actions={<Button variant="secondary" onClick={run} loading={busy} disabled={!text.trim()}>{res ? "Check again" : "Check"}</Button>}>
      <div className="grid gap-3 sm:grid-cols-2">
        <div><Label hint="optional">Date of the offence</Label><Input type="date" value={date} onChange={(e) => { setDate(e.target.value); setRes(null); }} /></div>
        <div><Label hint="optional">Investigation / trial pending on 1 July 2024?</Label>
          <Select value={pending} onChange={(e) => { setPending(e.target.value); setRes(null); }}>
            <option value="">Not sure / go by the offence date</option><option value="yes">Yes, pending then</option><option value="no">No, began after</option>
          </Select>
        </div>
      </div>
      {error && <p className="mt-2 text-sm text-bad-ink">{error}</p>}
      {res === null ? <p className="mt-3 text-sm text-ink-2">Finds every IPC, CrPC and Evidence Act section in the draft and shows the BNS, BNSS or BSA section it became (zero AI cost). With the dates, it says which one the draft should cite.</p>
        : res.items.length === 0 ? <p className="mt-3 text-sm text-muted">No IPC / CrPC / Evidence Act or BNS / BNSS / BSA section found in the draft.</p> : (
          <ul className="mt-3 divide-y divide-line">
            {res.items.map((it) => (
              <li key={`${it.code}-${it.number}`} className="py-2 text-sm">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-semibold text-ink">{NAMES[it.code] ?? it.code} s.{it.number}</span>
                  <span className="text-muted">→</span>
                  {it.counterparts.length ? it.counterparts.map((c, i) => (
                    <span key={i} className="text-ink">
                      {c.relation === "deleted" || !c.section ? <span className="text-warn-ink">no counterpart (dropped)</span>
                        : <>{NAMES[c.code] ?? c.code} s.{c.ref || c.section}{c.title && <span className="text-muted"> ({c.title})</span>}</>}
                      {c.needs_check && <Badge tone="warn">check table</Badge>}
                    </span>
                  )) : <span className="text-muted">not in the correspondence table</span>}
                  {it.verdict === "wrong" ? <Badge tone="bad">wrong law for these dates</Badge> : it.verdict === "check" ? <Badge tone="warn">check the date</Badge> : <Badge tone="good">fine</Badge>}
                </div>
                {it.note && <p className="mt-1 text-xs text-ink-2">{it.note}</p>}
              </li>
            ))}
          </ul>
        )}
      {res && <p className="mt-3 text-xs text-muted">{res.source}</p>}
    </Card>
  );
}
