"use client";

import clsx from "clsx";
import { Award, Copy, Gift, QrCode as QrIcon, Share2 } from "lucide-react";
import { useEffect, useState } from "react";
import { QrCode } from "@/components/QrCode";
import { Alert, Button, Card, Input } from "@/components/ui";
import { api } from "@/lib/api";

type Msg = { tone: "good" | "bad"; text: string } | null;
interface Level { needed: number; name: string; months: number }
interface Programme {
  qualified: number; level: string | null; months_as_referrer: number; months_as_joiner: number; months_total: number;
  next: { name: string; needed: number; left: number; months: number } | null; levels: Level[]; joiner_months: number;
}
interface Referral {
  code: string; url: string; count: number; account_type: string; programme: Programme;
  referred: { name: string; account: string; joined: string; set_up: boolean; status: string }[];
}

const STATUS: Record<string, { text: string; cls: string }> = {
  counts: { text: "Counts", cls: "bg-good/10 text-good-ink" },
  setting_up: { text: "Setting up", cls: "bg-surface-2 text-ink-2" },
  verification: { text: "Verification pending", cls: "bg-warn/15 text-warn-ink" },
  not_used: { text: "Not used yet", cls: "bg-surface-2 text-ink-2" },
  same_team: { text: "Your own team: not counted", cls: "bg-surface-2 text-muted" },
  suspended: { text: "Not counted", cls: "bg-bad/10 text-bad-ink" },
};

// What each kind of member would tell the people they invite
const PITCH: Record<string, string> = {
  advocate: "I use Nyay Apex for research, drafts in court format, cause lists and my case diary.",
  firm: "Our chamber runs research, drafting, cause lists and the registry queue on Nyay Apex.",
  corporate: "Our legal team tracks litigation, research and drafts on Nyay Apex.",
  student: "I learn research and drafting on Nyay Apex, with real Bare Acts and judgments.",
  individual: "Nyay Apex explains legal papers and the law in simple words, in Hindi too.",
  client: "Nyay Apex explains legal papers and the law in simple words, in Hindi too.",
};

const months = (n: number) => `${n} free month${n === 1 ? "" : "s"}`;

/** The account's own sign-up link, its level in the referral programme, and the people who joined through it. */
export function ReferralCard() {
  const [ref, setRef] = useState<Referral | null>(null);
  const [msg, setMsg] = useState<Msg>(null);
  const [showQr, setShowQr] = useState(false);
  useEffect(() => { api<Referral>("/api/auth/referral").then(setRef).catch((e) => setMsg({ tone: "bad", text: e.message })); }, []);
  const text = ref ? `${PITCH[ref.account_type] ?? PITCH.individual} Create your account with my link and we both get ${months(ref.programme.joiner_months)} when paid plans start: ${ref.url}` : "";
  const day = (iso: string) => new Date(iso.endsWith("Z") || iso.includes("+") ? iso : `${iso}Z`).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
  const p = ref?.programme;
  const prevNeed = p ? [...p.levels].reverse().find((l) => l.needed <= p.qualified)?.needed ?? 0 : 0;
  const pct = p?.next ? Math.round(100 * (p.qualified - prevNeed) / (p.next.needed - prevNeed)) : 100;

  return (
    <Card title={<span id="refer" className="flex items-center gap-2"><Gift className="h-4 w-4 text-muted" />Refer to Nyay Apex</span>}>
      <div className="@container space-y-3 text-sm">
        <p className="text-ink-2">Share your link with advocates, law firms, students or anyone who needs legal help. For every person who joins and starts
          using Nyay Apex, you move up a level and bank free months of the paid plan; they get {p ? months(p.joiner_months) : "a free month"} too.</p>
        {ref && p ? (
          <>
            <div className="rounded-xl border border-line p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="flex min-w-0 items-center gap-2 font-medium text-ink"><Award className="h-4 w-4 text-brand dark:text-accent" />{p.level ?? "No level yet"}</span>
                <span className="text-xs text-ink-2"><b className="text-ink">{months(p.months_total)}</b> banked for the paid plan</span>
              </div>
              <div className="mt-2 h-2 overflow-hidden rounded-full bg-surface-2" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
                <div className="h-full rounded-full bg-brand dark:bg-accent" style={{ width: `${pct}%` }} />
              </div>
              <p className="mt-1.5 text-xs text-ink-2">{p.next
                ? `${p.qualified} counted · ${p.next.left} more to become ${p.next.name} (${months(p.next.months)})`
                : `${p.qualified} counted · top level reached`}</p>
              <ol className="mt-2 grid grid-cols-2 gap-1.5 text-xs @md:grid-cols-4">
                {p.levels.map((l) => (
                  <li key={l.name} className={clsx("min-w-0 break-words rounded-lg border px-2 py-1.5 leading-snug", p.qualified >= l.needed ? "border-brand bg-brand/5 text-ink" : "border-line text-muted")}>
                    <div className="font-medium">{l.name}</div><div>{l.needed} · {months(l.months)}</div>
                  </li>
                ))}
              </ol>
              {p.months_as_joiner > 0 && <p className="mt-2 text-xs text-good-ink">Includes your welcome bonus for joining through a member&apos;s link.</p>}
            </div>
            <div className="flex min-w-0 gap-2"><Input readOnly value={ref.url} className="min-w-0 flex-1 truncate font-mono text-xs" onFocus={(e) => e.target.select()} aria-label="Your referral link" />
              <Button variant="secondary" title="Copy" className="shrink-0" onClick={() => navigator.clipboard.writeText(ref.url).then(() => setMsg({ tone: "good", text: "Link copied." }))}><Copy className="h-4 w-4" /></Button></div>
            <div className="flex flex-wrap items-center gap-2">
              <a href={`https://wa.me/?text=${encodeURIComponent(text)}`} target="_blank" rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm text-ink hover:bg-surface-2">
                <Share2 className="h-4 w-4" />Share on WhatsApp</a>
              <button type="button" onClick={() => setShowQr(!showQr)} aria-expanded={showQr}
                className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm text-ink hover:bg-surface-2">
                <QrIcon className="h-4 w-4" />{showQr ? "Hide QR code" : "QR code"}</button>
              <span className="text-xs text-muted">Your code: <b className="font-mono text-ink">{ref.code}</b></span>
            </div>
            {showQr && (
              <div className="flex flex-col items-center gap-2 rounded-xl border border-line p-3 @sm:flex-row @sm:items-start @sm:gap-4">
                <QrCode value={ref.url} size={150} file={`nyay-apex-referral-${ref.code}`} />
                <p className="text-xs text-ink-2">Show this on your phone, or print it on your visiting card or chamber notice board. Anyone who scans it
                  opens the Nyay Apex sign-up page with your code already filled in, so you get the credit. The link above works the same way.</p>
              </div>
            )}
            <div className="border-t border-line pt-3">
              <div className="text-xs font-medium text-muted">Joined through your link ({ref.count})</div>
              {ref.count === 0 ? <p className="mt-1 text-xs text-muted">No one yet.</p> : (
                <ul className="mt-2 divide-y divide-line">
                  {ref.referred.map((r, i) => {
                    const s = STATUS[r.status] ?? STATUS.not_used;
                    return (
                      <li key={i} className="flex items-center justify-between gap-2 py-1.5">
                        <span className="min-w-0 text-ink">{r.name || "Name not added yet"}{r.account && <span className="text-xs text-muted"> · {r.account}</span>}
                          <span className="block text-xs text-muted">{day(r.joined)}</span></span>
                        <span className={clsx("shrink-0 rounded-md px-2 py-0.5 text-xs font-medium", s.cls)}>{s.text}</span>
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>
            <details className="text-xs text-ink-2">
              <summary className="cursor-pointer font-medium text-ink">How it works</summary>
              <ul className="mt-2 list-disc space-y-1 pl-5">
                <li>A person counts once they finish setting up, are verified (advocates and students), and use Nyay Apex: add a matter or a document, or come back on another day.</li>
                <li>Members of your own team or chamber do not count: invite them from Team &amp; Roles instead.</li>
                <li>Free months are banked now and applied to your account when paid plans start. Your level&apos;s months are not added together: reaching Supporter gives 3 months in all.</li>
                <li>Rewards are only for accounts on Nyay Apex. Nothing is ever given for clients, consultations or briefs, and levels are not shown on the public directory.</li>
                <li>Accounts made only to collect rewards are not counted. Nyay Apex may change or end the programme before paid plans start.</li>
              </ul>
            </details>
          </>
        ) : !msg && <p className="text-xs text-muted">Loading…</p>}
        {msg && <Alert tone={msg.tone}>{msg.text}</Alert>}
      </div>
    </Card>
  );
}
