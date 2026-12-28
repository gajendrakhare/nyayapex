"use client";

import clsx from "clsx";
import { Ban, Search, ShieldCheck, Undo2, X } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Panel, usd, when } from "@/components/control/kit";
import { Alert, Badge, Button, Input, Select, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { useQueryParam } from "@/lib/hooks";

interface UserRow {
  id: number; name: string; email: string | null; phone: string | null; role: string | null; kind: string;
  workspace: { id: number; name: string; type: string } | null; verification: string; onboarded: boolean;
  created_at: string; last_login_at: string | null; suspended: boolean; is_admin: boolean; ws_cost_30d: number;
  referred_by: { id: number; name: string } | null;
}
interface Page { total: number; page: number; pages: number; users: UserRow[] }
interface Detail {
  id: number; name: string; email: string | null; phone: string | null; role: string | null; verification: string; profile: Record<string, unknown>;
  onboarded: boolean; created_at: string; last_login_at: string | null; suspended_at: string | null; is_admin: boolean; has_password: boolean;
  referred_by: { id: number; name: string; email: string | null; phone: string | null } | null;
  referrals: { id: number; name: string; email: string | null; phone: string | null; created_at: string; status: string }[];
  programme: { qualified: number; level: string | null; months_total: number };
  workspace: null | { id: number; name: string; type: string; created_at: string; members: { id: number; name: string; email: string | null; role: string | null }[];
    matters: number; documents: number; ai_usd_30d: number; ai_usd_all: number; ai_by_feature: { name: string; usd: number; calls: number }[] };
}

const VER_TONE: Record<string, "good" | "warn" | "bad" | "neutral"> = { verified: "good", pending: "warn", rejected: "bad" };

export default function ControlUsers() {
  const [q, setQ] = useState("");
  const [type, setType] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState<Page | null>(null);
  const [error, setError] = useState<string | null>(null);
  const idParam = useQueryParam("id");
  const [openId, setOpenId] = useState<number | null>(null);

  const load = useCallback(() => {
    const p = new URLSearchParams({ q, type, status, page: String(page) });
    api<Page>(`/api/control/users?${p}`).then((r) => { setData(r); setError(null); }).catch((e) => setError(e.message));
  }, [q, type, status, page]);
  useEffect(() => { const t = setTimeout(load, 250); return () => clearTimeout(t); }, [load]);
  useEffect(() => { if (idParam) setOpenId(Number(idParam)); }, [idParam]);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-ink">Users &amp; accounts</h1>
        <p className="text-xs text-muted">{data ? `${data.total.toLocaleString("en-IN")} matching` : "Loading…"}</p>
      </div>
      <div className="flex flex-wrap gap-2">
        <div className="relative min-w-64 flex-1">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
          <Input value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} placeholder="Name, email, mobile or chamber" className="pl-9" />
        </div>
        <Select value={type} onChange={(e) => { setType(e.target.value); setPage(1); }} className="w-44">
          <option value="">All account types</option>
          {["advocate", "firm", "corporate", "student", "individual"].map((t) => <option key={t} value={t}>{t}</option>)}
          <option value="none">No account yet</option>
        </Select>
        <Select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }} className="w-48">
          <option value="">Any status</option><option value="pending">Verification pending</option><option value="active_7d">Active in 7 days</option><option value="referred">Joined via referral</option>
          <option value="not_onboarded">Not onboarded</option><option value="suspended">Suspended</option>
        </Select>
      </div>
      {error && <Alert tone="bad">{error}</Alert>}

      <div className="overflow-x-auto rounded-xl border border-line bg-surface">
        {!data ? <div className="flex justify-center py-16"><Spinner /></div> : (
          <table className="w-full min-w-[56rem] text-sm">
            <thead className="border-b border-line text-left text-xs text-muted">
              <tr><th className="px-4 py-2.5 font-medium">User</th><th className="font-medium">Account</th><th className="font-medium">Verification</th>
                <th className="font-medium">Joined</th><th className="font-medium">Last login</th><th className="pr-4 text-right font-medium">AI 30d</th></tr>
            </thead>
            <tbody className="divide-y divide-line">
              {data.users.map((u) => (
                <tr key={u.id} onClick={() => setOpenId(u.id)} className={clsx("cursor-pointer hover:bg-surface-2", u.suspended && "opacity-60")}>
                  <td className="px-4 py-2">
                    <div className="flex items-center gap-1.5 text-ink">{u.name || "—"}{u.is_admin && <ShieldCheck className="h-3.5 w-3.5 text-brand dark:text-accent" />}{u.suspended && <Badge tone="bad">suspended</Badge>}</div>
                    <div className="text-xs text-muted">{u.email ?? ""}{u.email && u.phone ? " · " : ""}{u.phone ?? ""}</div>
                  </td>
                  <td>{u.workspace ? <><div className="text-ink">{u.workspace.name}</div><div className="text-xs text-muted">{u.workspace.type} · {u.role}</div></> : <Badge tone="warn">not onboarded</Badge>}</td>
                  <td><Badge tone={VER_TONE[u.verification] ?? "neutral"}>{u.verification.replace("_", " ")}</Badge></td>
                  <td className="text-xs text-ink-2">{when(u.created_at)}{u.referred_by && <div className="text-muted">referred by {u.referred_by.name || `#${u.referred_by.id}`}</div>}</td>
                  <td className="text-xs text-ink-2">{when(u.last_login_at)}</td>
                  <td className="pr-4 text-right tabular-nums text-ink">{u.ws_cost_30d ? usd(u.ws_cost_30d) : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      {data && data.pages > 1 && (
        <div className="flex items-center justify-end gap-2 text-sm">
          <Button variant="secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</Button>
          <span className="text-ink-2">Page {data.page} of {data.pages}</span>
          <Button variant="secondary" disabled={page >= data.pages} onClick={() => setPage(page + 1)}>Next</Button>
        </div>
      )}
      {openId && <UserDrawer id={openId} onClose={() => setOpenId(null)} onChanged={load} />}
    </div>
  );
}

function UserDrawer({ id, onClose, onChanged }: { id: number; onClose: () => void; onChanged: () => void }) {
  const [u, setU] = useState<Detail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback(() => api<Detail>(`/api/control/users/${id}`).then(setU).catch((e) => setError(e.message)), [id]);
  useEffect(() => { load(); }, [load]);

  async function toggle() {
    if (!u) return;
    const suspend = !u.suspended_at;
    if (!confirm(suspend ? `Suspend ${u.name || u.email || u.phone}? They will be logged out and cannot log in.` : "Restore this account?")) return;
    setBusy(true);
    try { await api(`/api/control/users/${id}/suspend`, { method: "POST", json: { suspended: suspend } }); await load(); onChanged(); }
    catch (e) { setError((e as Error).message); }
    setBusy(false);
  }

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative h-full w-full max-w-lg overflow-y-auto bg-surface p-6 shadow-xl">
        <button onClick={onClose} className="absolute right-4 top-4 rounded-lg p-1.5 text-ink-2 hover:bg-surface-2"><X className="h-5 w-5" /></button>
        {error && <Alert tone="bad">{error}</Alert>}
        {!u ? <div className="flex justify-center py-16"><Spinner /></div> : (
          <div className="space-y-5">
            <div>
              <h2 className="flex items-center gap-2 text-lg font-semibold text-ink">{u.name || "Unnamed"}{u.is_admin && <Badge tone="good">platform admin</Badge>}</h2>
              <p className="text-sm text-ink-2">{u.email ?? "no email"} · {u.phone ?? "no mobile"}</p>
              <p className="mt-1 text-xs text-muted">Joined {when(u.created_at)} · last login {when(u.last_login_at)} · {u.has_password ? "password set" : "OTP login only"}</p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Badge tone={VER_TONE[u.verification] ?? "neutral"}>verification: {u.verification.replace("_", " ")}</Badge>
              {u.suspended_at ? <Badge tone="bad">suspended {when(u.suspended_at)}</Badge> : <Badge tone="good">active</Badge>}
              {!u.onboarded && <Badge tone="warn">not onboarded</Badge>}
            </div>
            {(u.referred_by || u.referrals.length > 0) && (
              <Panel title="Referrals">
                <p className="text-sm text-ink-2">Referred by: {u.referred_by
                  ? <b className="text-ink">{u.referred_by.name || "Unnamed"} <span className="font-normal text-muted">({u.referred_by.email ?? u.referred_by.phone ?? `#${u.referred_by.id}`})</span></b>
                  : "no one (signed up directly)"}</p>
                {u.referrals.length > 0 && (<>
                  <div className="mt-3 text-xs font-medium text-muted">Brought in ({u.referrals.length}) · {u.programme.qualified} counting · {u.programme.level ?? "no level"} · {u.programme.months_total} months banked</div>
                  <ul className="mt-1 space-y-1 text-sm">{u.referrals.map((r) => <li key={r.id} className="flex justify-between gap-2"><span className="text-ink">{r.name || r.email || r.phone || `#${r.id}`}</span><span className="text-xs text-muted">{r.status.replace("_", " ")} · {when(r.created_at)}</span></li>)}</ul>
                </>)}
              </Panel>
            )}
            {Object.keys(u.profile).length > 0 && (
              <Panel title="Profile">
                <dl className="grid grid-cols-2 gap-x-4 gap-y-1.5 text-sm">
                  {Object.entries(u.profile).filter(([, v]) => v !== null && v !== "" && typeof v !== "object").map(([k, v]) => (
                    <div key={k}><dt className="text-xs text-muted">{k.replaceAll("_", " ")}</dt><dd className="text-ink">{String(v)}</dd></div>
                  ))}
                </dl>
              </Panel>
            )}
            {u.workspace && (
              <Panel title={`${u.workspace.name} · ${u.workspace.type}`}>
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div><div className="text-xs text-muted">Matters</div><div className="font-semibold text-ink">{u.workspace.matters}</div></div>
                  <div><div className="text-xs text-muted">Documents</div><div className="font-semibold text-ink">{u.workspace.documents}</div></div>
                  <div><div className="text-xs text-muted">AI spend 30 days</div><div className="font-semibold text-ink">{usd(u.workspace.ai_usd_30d)}</div></div>
                  <div><div className="text-xs text-muted">AI spend all time</div><div className="font-semibold text-ink">{usd(u.workspace.ai_usd_all)}</div></div>
                </div>
                {u.workspace.ai_by_feature.length > 0 && (
                  <ul className="mt-3 space-y-1 text-xs text-ink-2">{u.workspace.ai_by_feature.map((f) => <li key={f.name} className="flex justify-between"><span>{f.name}</span><span className="tabular-nums">{usd(f.usd)} · {f.calls} calls</span></li>)}</ul>
                )}
                <div className="mt-4 text-xs font-medium text-muted">Members ({u.workspace.members.length})</div>
                <ul className="mt-1 space-y-1 text-sm">{u.workspace.members.map((m) => <li key={m.id} className="flex justify-between gap-2"><span className="text-ink">{m.name || m.email}</span><span className="text-xs text-muted">{m.role}</span></li>)}</ul>
              </Panel>
            )}
            {!u.is_admin && (
              <Button variant={u.suspended_at ? "secondary" : "danger"} onClick={toggle} loading={busy} className="w-full">
                {u.suspended_at ? <><Undo2 className="h-4 w-4" />Restore account</> : <><Ban className="h-4 w-4" />Suspend account</>}
              </Button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
