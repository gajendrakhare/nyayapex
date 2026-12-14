"use client";

import { CheckCircle2, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { Panel, Stat, num, when } from "@/components/control/kit";
import { Alert, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

interface Sys {
  disk: { total_gb: number; free_gb: number; used_pct: number }; ai_configured: boolean; db: string; db_size_mb: number | null;
  jobs: { name: string; last_day: string; at: string }[]; tables: Record<string, number>; server_time: string;
}

export default function ControlSystem() {
  const [s, setS] = useState<Sys | null>(null);
  const [health, setHealth] = useState<boolean | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Sys>("/api/control/system").then(setS).catch((e) => setError(e.message));
    api("/api/health").then(() => setHealth(true)).catch(() => setHealth(false));
  }, []);

  if (!s) return error ? <Alert tone="bad">{error}</Alert> : <div className="flex justify-center py-24"><Spinner /></div>;
  const ok = (b: boolean | null, label: string) => (
    <div className="flex items-center gap-2 text-sm">{b ? <CheckCircle2 className="h-4 w-4 text-good-ink" /> : <XCircle className="h-4 w-4 text-bad-ink" />}<span className="text-ink">{label}</span><span className="text-xs text-muted">{b ? "OK" : "problem"}</span></div>
  );

  return (
    <div className="space-y-6">
      <div><h1 className="text-xl font-semibold text-ink">System health</h1><p className="text-xs text-muted">Server time {when(s.server_time)}</p></div>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Disk free" value={`${s.disk.free_gb} GB`} sub={`${s.disk.used_pct}% of ${s.disk.total_gb} GB used`} tone={s.disk.used_pct > 90 ? "bad" : s.disk.used_pct > 80 ? "warn" : undefined} />
        <Stat label="Database" value={s.db_size_mb !== null ? `${num(Math.round(s.db_size_mb))} MB` : "—"} sub={s.db} />
        <Stat label="Background jobs" value={s.jobs.length} sub="daily jobs with a recorded run" />
        <Stat label="AI provider" value={s.ai_configured ? "Connected" : "Not set"} tone={s.ai_configured ? undefined : "bad"} sub="API key configured on server" />
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title="Services">
          <div className="space-y-2">{ok(health, "API")}{ok(s.ai_configured, "AI provider key")}{ok(s.disk.used_pct < 90, "Disk space")}</div>
        </Panel>
        <Panel title="Daily jobs (last run)">
          {s.jobs.length ? (
            <ul className="divide-y divide-line text-sm">{s.jobs.map((j) => <li key={j.name} className="flex justify-between py-1.5"><span className="text-ink">{j.name}</span><span className="text-xs text-ink-2">{when(j.at)}</span></li>)}</ul>
          ) : <p className="text-sm text-muted">No job runs recorded.</p>}
        </Panel>
      </div>
      <Panel title="Largest tables (rows)">
        <div className="grid gap-x-8 gap-y-1 text-sm sm:grid-cols-2">
          {Object.entries(s.tables).map(([t, n]) => <div key={t} className="flex justify-between"><span className="text-ink-2">{t}</span><span className="tabular-nums text-ink">{num(n)}</span></div>)}
        </div>
      </Panel>
    </div>
  );
}
