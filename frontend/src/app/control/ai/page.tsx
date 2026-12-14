"use client";

import { useEffect, useState } from "react";
import { Panel, usd, when } from "@/components/control/kit";
import { Alert, Badge, Select, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

interface Call { id: number; at: string; feature: string; model: string; workspace: string | null; input: number; output: number; cache_read: number; usd: number; cached: boolean }

export default function ControlAI() {
  const [days, setDays] = useState("7");
  const [rows, setRows] = useState<Call[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [feature, setFeature] = useState("");

  useEffect(() => {
    let off = false;
    api<Call[]>(`/api/control/ai?days=${days}`).then((r) => { if (!off) setRows(r); }).catch((e) => !off && setError(e.message));
    return () => { off = true; };
  }, [days]);

  const shown = (rows ?? []).filter((r) => !feature || r.feature === feature);
  const features = [...new Set((rows ?? []).map((r) => r.feature))].sort();
  const total = shown.reduce((s, r) => s + r.usd, 0);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-ink">AI usage</h1>
          <p className="text-xs text-muted">Latest 200 model calls. Cached answers cost nothing.</p>
        </div>
        <div className="flex gap-2">
          <Select value={feature} onChange={(e) => setFeature(e.target.value)} className="w-44"><option value="">All features</option>{features.map((f) => <option key={f}>{f}</option>)}</Select>
          <Select value={days} onChange={(e) => { setRows(null); setDays(e.target.value); }} className="w-36">
            <option value="1">Last 24 hours</option><option value="7">Last 7 days</option><option value="30">Last 30 days</option><option value="90">Last 90 days</option>
          </Select>
        </div>
      </div>
      {error && <Alert tone="bad">{error}</Alert>}
      <Panel title={`${shown.length} call(s) · ${usd(total)}`}>
        {!rows ? <div className="flex justify-center py-12"><Spinner /></div> : shown.length === 0 ? <p className="text-sm text-muted">No AI calls in this period.</p> : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[52rem] text-sm">
              <thead className="text-left text-xs text-muted"><tr>
                <th className="pb-2 font-medium">When</th><th className="pb-2 font-medium">Feature</th><th className="pb-2 font-medium">Model</th><th className="pb-2 font-medium">Account</th>
                <th className="pb-2 text-right font-medium">In</th><th className="pb-2 text-right font-medium">Out</th><th className="pb-2 text-right font-medium">Cost</th></tr></thead>
              <tbody className="divide-y divide-line">
                {shown.map((r) => (
                  <tr key={r.id}>
                    <td className="py-1.5 text-xs text-ink-2">{when(r.at)}</td>
                    <td className="text-ink">{r.feature}</td>
                    <td className="text-xs text-ink-2">{r.model}</td>
                    <td className="text-ink-2">{r.workspace ?? "—"}</td>
                    <td className="text-right tabular-nums text-ink-2">{r.input.toLocaleString("en-IN")}</td>
                    <td className="text-right tabular-nums text-ink-2">{r.output.toLocaleString("en-IN")}</td>
                    <td className="text-right tabular-nums text-ink">{r.cached ? <Badge tone="good">cached</Badge> : usd(r.usd)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </div>
  );
}
