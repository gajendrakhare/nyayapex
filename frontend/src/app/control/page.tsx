"use client";

import { AlertTriangle, RefreshCw } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { DayBars, Panel, RankBars, Stat, num, usd, when, type Point } from "@/components/control/kit";
import { Alert, Badge, Button, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

interface Row { name: string; usd: number; calls: number }
interface Overview {
  users: Record<"total" | "new_24h" | "new_7d" | "new_30d" | "active_7d" | "active_30d" | "not_onboarded" | "pending_verification" | "suspended", number>;
  workspaces_by_type: Record<string, number>;
  ai: { today: { usd: number; calls: number }; d7: { usd: number; calls: number }; d30: { usd: number; calls: number }; all: { usd: number; calls: number }; cache_hits: number };
  ai_by_feature: Row[]; ai_by_model: Row[]; top_workspaces: (Row & { id: number; type: string })[];
  spend_series: Point[]; signup_series: Point[];
  content: { judgments: number; records: number; docs_failed: number; docs_queued: number; statutes: number; provisions: number; matters: number;
    matters_by_court: Record<string, number>; consultations: number; profiles_published: number };
  inbox: { incidents_open: number; enquiries_new: number; verifications: number };
  recent_users: { id: number; name: string; email: string | null; phone: string | null; created_at: string; type: string | null; onboarded: boolean }[];
  generated_at: string;
}

const TYPE_LABEL: Record<string, string> = { advocate: "Advocates", firm: "Firms", corporate: "Corporate", student: "Students", individual: "Individuals" };
const COURT_LABEL: Record<string, string> = { DISTRICT: "District", HC: "High Court", TRIBUNAL: "Tribunal", SC: "Supreme Court", OTHER: "Other" };

export default function ControlDashboard() {
  const [d, setD] = useState<Overview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback(() => {
    setBusy(true);
    api<Overview>("/api/control/overview").then((r) => { setD(r); setError(null); }).catch((e) => setError(e.message)).finally(() => setBusy(false));
  }, []);
  useEffect(() => { load(); const t = setInterval(load, 60000); return () => clearInterval(t); }, [load]);

  if (!d) return error ? <Alert tone="bad">{error}</Alert> : <div className="flex justify-center py-24"><Spinner /></div>;
  const attention = d.inbox.verifications + d.inbox.incidents_open + d.inbox.enquiries_new + d.content.docs_failed;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-ink">Dashboard</h1>
          <p className="text-xs text-muted">Updated {when(d.generated_at)} · refreshes every minute</p>
        </div>
        <Button variant="secondary" onClick={load} loading={busy}><RefreshCw className="h-4 w-4" />Refresh</Button>
      </div>

      {attention > 0 && (
        <div className="flex flex-wrap items-center gap-3 rounded-xl border border-warn/60 bg-surface px-4 py-3 text-sm">
          <AlertTriangle className="h-4 w-4 text-warn-ink" /><span className="font-medium text-ink">Needs attention:</span>
          {d.inbox.verifications > 0 && <Link href="/control/inbox" className="text-brand hover:underline dark:text-accent">{d.inbox.verifications} verification(s) waiting</Link>}
          {d.inbox.incidents_open > 0 && <Link href="/control/inbox" className="text-brand hover:underline dark:text-accent">{d.inbox.incidents_open} open AI issue(s)</Link>}
          {d.inbox.enquiries_new > 0 && <Link href="/control/inbox" className="text-brand hover:underline dark:text-accent">{d.inbox.enquiries_new} new enquiry(ies)</Link>}
          {d.content.docs_failed > 0 && <span className="text-ink-2">{d.content.docs_failed} document(s) failed processing</span>}
        </div>
      )}

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Total users" value={num(d.users.total)} sub={`+${d.users.new_24h} today · +${d.users.new_7d} this week`} />
        <Stat label="Active (7 days)" value={num(d.users.active_7d)} sub={`${num(d.users.active_30d)} in 30 days`} />
        <Stat label="AI spend today" value={usd(d.ai.today.usd)} sub={`${num(d.ai.today.calls)} calls`} />
        <Stat label="AI spend (30 days)" value={usd(d.ai.d30.usd)} sub={`${usd(d.ai.d7.usd)} in 7 days · ${usd(d.ai.all.usd)} all time`} />
        <Stat label="Matters" value={num(d.content.matters)} sub={Object.entries(d.content.matters_by_court).map(([k, v]) => `${COURT_LABEL[k] ?? k} ${v}`).join(" · ") || "—"} />
        <Stat label="Judgments in library" value={num(d.content.judgments)} sub={`${num(d.content.records)} client records`} />
        <Stat label="Bare acts" value={num(d.content.statutes)} sub={`${num(d.content.provisions)} provisions`} />
        <Stat label="Waiting on you" value={num(attention)} tone={attention ? "warn" : undefined} sub={`${d.users.not_onboarded} not onboarded · ${d.users.suspended} suspended`} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title="AI spend per day (USD, last 30 days)">
          <DayBars points={d.spend_series} label={`${usd(d.spend_series.reduce((s, p) => s + p.value, 0))} in 30 days`} format={(p) => `${usd(p.value)} · ${p.count} calls`} />
        </Panel>
        <Panel title="New sign-ups per day (last 30 days)">
          <DayBars points={d.signup_series} label={`${num(d.signup_series.reduce((s, p) => s + p.value, 0))} sign-ups in 30 days`} format={(p) => `${p.value} sign-up(s)`} />
        </Panel>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Panel title="AI spend by feature (30 days)">
          <RankBars rows={d.ai_by_feature} value={(r: Row) => r.usd} label={(r: Row) => `${usd(r.usd)} · ${num(r.calls)}`} />
        </Panel>
        <Panel title="AI spend by model (30 days)">
          <RankBars rows={d.ai_by_model} value={(r: Row) => r.usd} label={(r: Row) => `${usd(r.usd)} · ${num(r.calls)}`} />
          <p className="mt-3 text-xs text-muted">{num(d.ai.cache_hits)} answers served from the local cache (no charge).</p>
        </Panel>
        <Panel title="Accounts by type">
          <RankBars rows={Object.entries(d.workspaces_by_type).map(([k, v]) => ({ name: TYPE_LABEL[k] ?? k, v })).sort((a, b) => b.v - a.v)}
            value={(r: { v: number }) => r.v} label={(r: { v: number }) => num(r.v)} />
          <p className="mt-3 text-xs text-muted">{num(d.content.profiles_published)} public advocate profiles · {num(d.content.consultations)} consultations</p>
        </Panel>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title="Top accounts by AI spend (30 days)">
          {d.top_workspaces.length ? (
            <table className="w-full text-sm">
              <thead><tr className="text-left text-xs text-muted"><th className="pb-2 font-medium">Account</th><th className="pb-2 font-medium">Type</th><th className="pb-2 text-right font-medium">Calls</th><th className="pb-2 text-right font-medium">Spend</th></tr></thead>
              <tbody className="divide-y divide-line">
                {d.top_workspaces.map((w) => (
                  <tr key={w.id ?? w.name}><td className="py-1.5 text-ink">{w.name}</td><td className="text-ink-2">{w.type ?? "—"}</td>
                    <td className="text-right tabular-nums text-ink-2">{num(w.calls)}</td><td className="text-right tabular-nums text-ink">{usd(w.usd)}</td></tr>
                ))}
              </tbody>
            </table>
          ) : <p className="text-sm text-muted">No AI usage in 30 days.</p>}
        </Panel>
        <Panel title="Latest sign-ups" actions={<Link href="/control/users" className="text-xs text-brand hover:underline dark:text-accent">All users</Link>}>
          <ul className="divide-y divide-line">
            {d.recent_users.map((u) => (
              <li key={u.id} className="flex items-center justify-between gap-2 py-2 text-sm">
                <Link href={`/control/users?id=${u.id}`} className="min-w-0">
                  <div className="truncate text-ink">{u.name || u.email || u.phone || `User ${u.id}`}</div>
                  <div className="truncate text-xs text-muted">{u.email ?? u.phone} · {when(u.created_at)}</div>
                </Link>
                {u.onboarded ? <Badge>{TYPE_LABEL[u.type ?? ""] ?? u.type ?? "—"}</Badge> : <Badge tone="warn">not onboarded</Badge>}
              </li>
            ))}
          </ul>
        </Panel>
      </div>
      <PagesUsed />
    </div>
  );
}

interface Pages { days: number; types: Record<string, { people: number; pages: { path: string; views: number; people: number }[] }> }

/** Where members of each account type actually go (paths only), to find the pages people never reach. */
function PagesUsed() {
  const [days, setDays] = useState(30);
  const [p, setP] = useState<Pages | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => { api<Pages>(`/api/control/pages?days=${days}`).then(setP).catch((e) => setError(e.message)); }, [days]);
  const types = p ? Object.entries(p.types).sort((a, b) => b[1].people - a[1].people) : [];
  return (
    <Panel title="Pages used, by account type"
      actions={<select value={days} onChange={(e) => setDays(Number(e.target.value))} className="rounded border border-line bg-surface px-2 py-1 text-xs" aria-label="Period">
        {[7, 30, 90].map((n) => <option key={n} value={n}>Last {n} days</option>)}</select>}>
      {error ? <Alert tone="bad">{error}</Alert> : !p ? <Spinner /> : !types.length ? (
        <p className="text-sm text-muted">No page views recorded yet. They are counted from this release on.</p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {types.map(([t, g]) => (
            <div key={t}>
              <div className="mb-1 text-sm font-medium text-ink">{TYPE_LABEL[t] ?? t} <span className="text-xs font-normal text-muted">· {num(g.people)} people</span></div>
              <table className="w-full text-xs">
                <thead><tr className="text-left text-muted"><th className="py-1 font-normal">Page</th><th className="text-right font-normal">People</th><th className="text-right font-normal">Views</th></tr></thead>
                <tbody>{g.pages.map((r) => (
                  <tr key={r.path} className="border-t border-line"><td className="py-1 font-mono text-ink">{r.path}</td>
                    <td className="text-right tabular-nums text-ink">{num(r.people)}</td><td className="text-right tabular-nums text-ink-2">{num(r.views)}</td></tr>
                ))}</tbody>
              </table>
            </div>
          ))}
        </div>
      )}
    </Panel>
  );
}
