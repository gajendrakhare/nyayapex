"use client";

import { Gift } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Panel, Stat } from "@/components/control/kit";
import { Alert, Badge, Empty, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

interface Row { id: number; name: string; email: string | null; phone: string | null; account: string; joined: number; counts: number; level: string | null; months: number }
interface Board { referrers: Row[]; joined: number; counts: number; joiner_months: number; referrer_months: number; levels: { needed: number; name: string; months: number }[] }

export default function ControlReferrals() {
  const [d, setD] = useState<Board | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => { api<Board>("/api/control/referrals").then(setD).catch((e) => setError(e.message)); }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-ink">Referrals</h1>
        <p className="text-xs text-muted">Pilot programme: free months are banked now and applied when paid plans start.
          {d && ` Levels: ${d.levels.map((l) => `${l.name} ${l.needed} → ${l.months} mo`).join(" · ")}.`}</p>
      </div>
      {error && <Alert tone="bad">{error}</Alert>}
      {!d && !error && <Spinner />}
      {d && (<>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Stat label="Joined through a link" value={d.joined} />
          <Stat label="Counting (set up and used)" value={d.counts} sub={d.joined ? `${Math.round((100 * d.counts) / d.joined)}% of those who joined` : undefined} />
          <Stat label="Months banked: referrers" value={d.referrer_months} />
          <Stat label="Months banked: people who joined" value={d.joiner_months} />
        </div>
        <Panel title="Referrers">
          {d.referrers.length ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="border-b border-line text-left text-xs text-muted">
                  <tr><th className="py-2 pr-3 font-medium">Member</th><th className="pr-3 font-medium">Account</th><th className="pr-3 text-right font-medium">Joined</th>
                    <th className="pr-3 text-right font-medium">Counting</th><th className="pr-3 font-medium">Level</th><th className="text-right font-medium">Months</th></tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {d.referrers.map((r) => (
                    <tr key={r.id}>
                      <td className="py-2 pr-3"><Link href={`/control/users?id=${r.id}`} className="text-ink hover:underline">{r.name || `#${r.id}`}</Link>
                        <div className="text-xs text-muted">{r.email ?? r.phone ?? ""}</div></td>
                      <td className="pr-3 text-xs text-ink-2">{r.account}</td>
                      <td className="pr-3 text-right tabular-nums">{r.joined}</td>
                      <td className="pr-3 text-right tabular-nums">{r.counts}</td>
                      <td className="pr-3">{r.level ? <Badge tone="good">{r.level}</Badge> : <span className="text-xs text-muted">—</span>}</td>
                      <td className="text-right tabular-nums">{r.months}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : <Empty icon={Gift} title="No one has joined through a referral link yet" />}
        </Panel>
      </>)}
    </div>
  );
}
