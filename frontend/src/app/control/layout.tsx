"use client";

import clsx from "clsx";
import { Activity, Bot, Gift, Inbox, LayoutDashboard, Loader2, LogOut, Server, ShieldCheck, Users } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import { Alert, Button, Input } from "@/components/ui";
import { api, dropLegacyToken, type Me } from "@/lib/api";
import { useAuth } from "@/lib/auth";

const NAV = [
  { href: "/control", label: "Dashboard", icon: LayoutDashboard },
  { href: "/control/users", label: "Users & accounts", icon: Users },
  { href: "/control/referrals", label: "Referrals", icon: Gift },
  { href: "/control/ai", label: "AI usage", icon: Bot },
  { href: "/control/inbox", label: "Verifications & inbox", icon: Inbox },
  { href: "/control/system", label: "System health", icon: Server },
];

export default function ControlLayout({ children }: { children: ReactNode }) {
  const { user, loading, refresh } = useAuth();
  const pathname = usePathname();

  if (loading) return <div className="grid min-h-screen place-items-center"><Loader2 className="h-6 w-6 animate-spin text-muted" /></div>;
  if (!user || !user.is_platform_admin) return <ControlLogin signedInAs={user} />;

  async function logout() {
    await api("/api/auth/logout", { method: "POST" }).catch(() => {});
    dropLegacyToken();
    await refresh();
  }

  return (
    <div className="flex min-h-screen bg-surface-2">
      <aside className="sticky top-0 hidden h-screen w-60 shrink-0 flex-col border-r border-line bg-surface lg:flex">
        <div className="flex items-center gap-2 border-b border-line px-5 py-4">
          <ShieldCheck className="h-5 w-5 text-brand dark:text-accent" />
          <div><div className="text-sm font-semibold text-ink">Nyay Apex</div><div className="text-[11px] uppercase tracking-wide text-muted">Control panel</div></div>
        </div>
        <nav className="flex-1 space-y-0.5 p-3">
          {NAV.map((n) => {
            const active = n.href === "/control" ? pathname === "/control" : pathname.startsWith(n.href);
            return (
              <Link key={n.href} href={n.href} className={clsx("flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm", active ? "bg-brand text-white" : "text-ink-2 hover:bg-surface-2")}>
                <n.icon className="h-4 w-4" />{n.label}
              </Link>
            );
          })}
        </nav>
        <div className="border-t border-line p-3 text-xs">
          <div className="truncate px-2 text-ink-2">{user.email}</div>
          <button onClick={logout} className="mt-2 flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-ink-2 hover:bg-surface-2"><LogOut className="h-3.5 w-3.5" />Log out</button>
        </div>
      </aside>
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2 overflow-x-auto border-b border-line bg-surface px-3 py-2 lg:hidden">
          {NAV.map((n) => <Link key={n.href} href={n.href} className={clsx("whitespace-nowrap rounded-md px-2.5 py-1 text-xs", pathname === n.href ? "bg-brand text-white" : "text-ink-2")}>{n.label}</Link>)}
          <button onClick={logout} className="ml-auto text-xs text-ink-2"><LogOut className="h-4 w-4" /></button>
        </div>
        <main className="mx-auto max-w-7xl p-4 lg:p-8">{children}</main>
      </div>
    </div>
  );
}

function ControlLogin({ signedInAs }: { signedInAs: Me | null }) {
  const { signIn, refresh } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(signedInAs ? "This account is not a platform admin. Log in with the admin account." : null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setError(null);
    try {
      const r = await api<{ user: Me }>("/api/auth/login", { method: "POST", json: { email, password } });
      if (!r.user.is_platform_admin) {
        await api("/api/auth/logout", { method: "POST" }).catch(() => {});
        await refresh();
        setError("This account is not a platform admin.");
      } else signIn(r.user);
    } catch (err) { setError((err as Error).message); }
    setBusy(false);
  }

  return (
    <div className="grid min-h-screen place-items-center bg-surface-2 p-4">
      <form onSubmit={submit} className="w-full max-w-sm rounded-2xl border border-line bg-surface p-7 shadow-sm">
        <div className="mb-6 flex items-center gap-2">
          <ShieldCheck className="h-6 w-6 text-brand dark:text-accent" />
          <div><div className="font-semibold text-ink">Nyay Apex</div><div className="text-xs uppercase tracking-wide text-muted">Admin control panel</div></div>
        </div>
        <label className="mb-1 block text-xs font-medium text-ink-2">Email</label>
        <Input type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <label className="mb-1 mt-3 block text-xs font-medium text-ink-2">Password</label>
        <Input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        {error && <div className="mt-3"><Alert tone="bad">{error}</Alert></div>}
        <Button type="submit" className="mt-5 w-full" loading={busy}><Activity className="h-4 w-4" />Log in to control panel</Button>
        <p className="mt-4 text-center text-[11px] text-muted">Only platform admin accounts can open this panel.</p>
      </form>
    </div>
  );
}
