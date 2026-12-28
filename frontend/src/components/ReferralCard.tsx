"use client";

import { Copy, Gift, Share2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Alert, Button, Card, Input } from "@/components/ui";
import { api } from "@/lib/api";

type Msg = { tone: "good" | "bad"; text: string } | null;

/** The member's own sign-up link and the people who joined through it (Login & Security, My public profile). */
interface Referral { code: string; url: string; count: number; referred: { name: string; account: string; joined: string; set_up: boolean }[] }

export function ReferralCard() {
  const [ref, setRef] = useState<Referral | null>(null);
  const [msg, setMsg] = useState<Msg>(null);
  useEffect(() => { api<Referral>("/api/auth/referral").then(setRef).catch((e) => setMsg({ tone: "bad", text: e.message })); }, []);
  const text = ref ? `I use Nyay Apex for the law and court matters. Create your account with my link: ${ref.url}` : "";
  const day = (iso: string) => new Date(iso.endsWith("Z") || iso.includes("+") ? iso : `${iso}Z`).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });

  return (
    <Card title={<span id="refer" className="flex items-center gap-2"><Gift className="h-4 w-4 text-muted" />Refer to Nyay Apex</span>}>
      <div className="space-y-3 text-sm">
        <p className="text-ink-2">Share your own link with advocates, law firms, students or anyone who needs legal help. Everyone who creates a Nyay Apex account through it is shown below as referred by you.</p>
        {ref ? (
          <>
            <div className="flex gap-2"><Input readOnly value={ref.url} className="font-mono text-xs" onFocus={(e) => e.target.select()} aria-label="Your referral link" />
              <Button variant="secondary" title="Copy" onClick={() => navigator.clipboard.writeText(ref.url).then(() => setMsg({ tone: "good", text: "Link copied." }))}><Copy className="h-4 w-4" /></Button></div>
            <div className="flex flex-wrap items-center gap-2">
              <a href={`https://wa.me/?text=${encodeURIComponent(text)}`} target="_blank" rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm text-ink hover:bg-surface-2">
                <Share2 className="h-4 w-4" />Share on WhatsApp</a>
              <span className="text-xs text-muted">Your code: <b className="font-mono text-ink">{ref.code}</b></span>
            </div>
            <div className="border-t border-line pt-3">
              <div className="text-xs font-medium text-muted">Joined through your link ({ref.count})</div>
              {ref.count === 0 ? <p className="mt-1 text-xs text-muted">No one yet.</p> : (
                <ul className="mt-2 divide-y divide-line">
                  {ref.referred.map((r, i) => (
                    <li key={i} className="flex items-center justify-between gap-2 py-1.5">
                      <span className="text-ink">{r.name || "Name not added yet"}{r.account && <span className="text-xs text-muted"> · {r.account}</span>}</span>
                      <span className="shrink-0 text-xs text-muted">{day(r.joined)}{!r.set_up && " · setting up"}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </>
        ) : !msg && <p className="text-xs text-muted">Loading…</p>}
        {msg && <Alert tone={msg.tone}>{msg.text}</Alert>}
      </div>
    </Card>
  );
}
