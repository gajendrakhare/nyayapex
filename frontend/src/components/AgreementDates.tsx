"use client";

import { BellRing } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Alert, Button, Card, Input, Label, Select } from "@/components/ui";
import { api } from "@/lib/api";

interface KeyDate { id: number; agreement: string; kind: string; due: string; note: string; status: string; draft_id: number | null; days_left: number }

const KINDS: [string, string][] = [
  ["expiry", "Agreement ends"], ["renewal", "Renewal due"], ["notice", "Last day to give notice"],
  ["lock_in", "Lock-in ends"], ["revision", "Rent / fee revision"], ["payment", "Payment due"], ["other", "Other"],
];
const kindLabel = (k: string) => KINDS.find(([v]) => v === k)?.[1] ?? k;

function when(d: number) {
  if (d < 0) return { text: `${-d} day${d === -1 ? "" : "s"} ago`, cls: "text-bad-ink" };
  if (d === 0) return { text: "today", cls: "text-bad-ink font-semibold" };
  if (d <= 30) return { text: `in ${d} day${d === 1 ? "" : "s"}`, cls: "text-warn-ink" };
  return { text: `in ${d} days`, cls: "text-muted" };
}

/** Dates in signed agreements that must not be missed, with reminders 30, 7 and 1 days before and on the day. */
export function AgreementDates({ agreement, draftId }: { agreement: string; draftId: number | null }) {
  const [rows, setRows] = useState<KeyDate[]>([]);
  const [f, setF] = useState({ agreement: "", kind: "expiry", due: "", note: "" });
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback(() => api<KeyDate[]>("/api/agreements/dates").then(setRows).catch(() => setRows([])), []);
  useEffect(() => { load(); }, [load]);

  async function add() {
    setErr(null); setBusy(true);
    try {
      await api("/api/agreements/dates", { method: "POST", json: { ...f, agreement: (f.agreement || agreement).trim(), draft_id: draftId } });
      setF({ agreement: "", kind: f.kind, due: "", note: "" });
      await load();
    } catch (e) { setErr((e as Error).message); }
    setBusy(false);
  }
  async function done(id: number) {
    await api(`/api/agreements/dates/${id}`, { method: "PATCH", json: { status: "done" } }).catch(() => null);
    load();
  }
  async function remove(id: number) {
    if (!confirm("Delete this date and its reminders?")) return;
    await api(`/api/agreements/dates/${id}`, { method: "DELETE" }).catch(() => null);
    load();
  }

  const name = f.agreement || agreement;
  return (
    <Card title={<span id="key-dates" className="flex scroll-mt-24 items-center gap-2"><BellRing className="h-4 w-4 text-muted" />Key dates and reminders</span>}>
      <div className="space-y-3 text-xs">
        <p className="text-ink-2">Add the end date, renewal, notice, lock-in or rent revision dates of a signed agreement. You get a reminder 30 days, 7 days and 1 day before, and on the day (in Nyay Apex, and on WhatsApp or email if they are on).</p>
        <div className="space-y-2">
          <div><Label>Agreement</Label><Input value={name} maxLength={200} onChange={(e) => setF({ ...f, agreement: e.target.value })} placeholder="e.g. Leave and licence, Flat 4B, Pune" /></div>
          <div className="grid grid-cols-2 gap-2">
            <div><Label>What</Label><Select value={f.kind} onChange={(e) => setF({ ...f, kind: e.target.value })}>{KINDS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</Select></div>
            <div><Label>Date</Label><Input type="date" value={f.due} onChange={(e) => setF({ ...f, due: e.target.value })} /></div>
          </div>
          <div><Label>Note (optional)</Label><Input value={f.note} maxLength={500} onChange={(e) => setF({ ...f, note: e.target.value })} placeholder="e.g. 2 months' notice in writing to the licensor" /></div>
          <Button variant="secondary" className="w-full" onClick={add} loading={busy} disabled={!f.due || name.trim().length < 2}>Add date</Button>
          {err && <Alert tone="bad">{err}</Alert>}
        </div>
        {rows.length > 0 && (
          <ul className="divide-y divide-line border-t border-line">
            {rows.map((r) => {
              const w = when(r.days_left);
              return (
                <li key={r.id} className="flex items-start justify-between gap-2 py-2">
                  <div className="min-w-0">
                    <div className="truncate font-medium text-ink" title={r.agreement}>{r.agreement}</div>
                    <div className="text-ink-2">{kindLabel(r.kind)}: {new Date(r.due + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })} <span className={w.cls}>({w.text})</span></div>
                    {r.note && <div className="text-muted">{r.note}</div>}
                  </div>
                  <div className="flex shrink-0 gap-2">
                    <button type="button" onClick={() => done(r.id)} className="text-muted hover:text-good-ink">Done</button>
                    <button type="button" onClick={() => remove(r.id)} className="text-muted hover:text-bad-ink">Delete</button>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </Card>
  );
}
