"use client";

import { BadgeCheck, Gavel, MapPin, Search, UserRoundSearch } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ALL_DISTRICTS } from "@/components/PlacePicker";
import { PageHero, Site } from "@/components/site/Site";
import { Badge, Input, Select, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { courtsLine, type AdvocateCard, type AdvocateOptions } from "@/lib/consult";

const EMPTY = { q: "", court: "", high_court: "", tribunal: "", area: "", city: "", lang: "" };

export default function AdvocatesPage() {
  const [opts, setOpts] = useState<AdvocateOptions | null>(null);
  const [f, setF] = useState(EMPTY);
  const [res, setRes] = useState<{ total: number; items: AdvocateCard[]; disclaimer: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => { api<AdvocateOptions>("/api/public/advocates/options").then(setOpts).catch(() => {}); }, []);
  useEffect(() => {
    const t = setTimeout(() => {
      const qs = new URLSearchParams(Object.entries(f).filter(([, v]) => v.trim()));
      api<{ total: number; items: AdvocateCard[]; disclaimer: string }>(`/api/public/advocates?${qs}`).then((r) => { setRes(r); setError(null); })
        .catch((e) => setError(e.message));
    }, 250);
    return () => clearTimeout(t);
  }, [f]);

  const set = (k: keyof typeof EMPTY) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value });

  return (
    <Site>
      <PageHero eyebrow="Find an advocate" title="Verified advocates for every court">
        Supreme Court, High Courts, district courts and tribunals. Every advocate listed here has had their Bar Council enrolment checked.
        Request a consultation, agree the fee with the advocate, and share your papers only if you choose to.
      </PageHero>

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
        <div className="rounded-2xl border border-line bg-surface p-4 shadow-[0_1px_2px_rgba(16,24,40,0.04)]">
          <div className="grid gap-3 md:grid-cols-4">
            <div className="relative md:col-span-2">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
              <Input value={f.q} onChange={set("q")} placeholder="Name, city or practice area" className="pl-9" />
            </div>
            <Input value={f.city} onChange={set("city")} placeholder="City / district" list="adv-districts" aria-label="City / district" />
            <datalist id="adv-districts">{ALL_DISTRICTS.map((d) => <option key={d} value={d} />)}</datalist>
            <Select value={f.lang} onChange={set("lang")}><option value="">Any language</option>{opts?.languages.map((x) => <option key={x}>{x}</option>)}</Select>
            <Select value={f.court} onChange={set("court")}><option value="">Any court</option>{opts?.court_levels.map((x) => <option key={x}>{x}</option>)}</Select>
            <Select value={f.high_court} onChange={set("high_court")}><option value="">Any High Court</option>{opts?.high_courts.map((x) => <option key={x}>{x}</option>)}</Select>
            <Select value={f.tribunal} onChange={set("tribunal")}><option value="">Any tribunal</option>{opts?.tribunals.map((x) => <option key={x}>{x}</option>)}</Select>
            <Select value={f.area} onChange={set("area")}><option value="">Any practice area</option>{opts?.practice_areas.map((x) => <option key={x}>{x}</option>)}</Select>
          </div>
        </div>

        {error && <p className="mt-6 text-sm text-bad-ink">{error}</p>}
        {!res && !error && <Spinner />}
        {res && (
          <>
            <p className="mt-6 text-sm text-ink-2">{res.total} advocate{res.total === 1 ? "" : "s"} · listed alphabetically</p>
            {res.items.length ? (
              <div className="mt-4 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {res.items.map((a) => (
                  <Link key={a.slug} href={`/advocate?u=${a.slug}`} className="group flex flex-col rounded-2xl border border-line bg-surface p-5 transition hover:-translate-y-0.5 hover:border-brand/30 hover:shadow-lg">
                    <div className="flex items-start gap-3">
                      <span className="grid h-12 w-12 shrink-0 place-items-center rounded-full bg-gradient-to-br from-brand to-[#173f8a] font-display text-lg font-semibold text-[#e2c25e]">
                        {a.display_name.replace(/^(adv\.?|advocate)\s+/i, "").charAt(0)}
                      </span>
                      <div className="min-w-0">
                        <div className="flex items-center gap-1.5 font-semibold text-ink">{a.display_name}{a.verified && <BadgeCheck className="h-4 w-4 shrink-0 text-good-ink" aria-label="Bar enrolment verified" />}</div>
                        <div className="text-xs text-ink-2">{a.designation}{a.state_bar_council ? ` · Bar Council of ${a.state_bar_council}` : ""}</div>
                      </div>
                    </div>
                    {courtsLine(a) && <div className="mt-3 flex gap-1.5 text-xs text-ink-2"><Gavel className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent-ink" />{courtsLine(a)}</div>}
                    {(a.city || a.state) && <div className="mt-1 flex gap-1.5 text-xs text-ink-2"><MapPin className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent-ink" />{[a.city, a.state].filter(Boolean).join(", ")}</div>}
                    <div className="mt-3 flex flex-wrap gap-1.5">{a.practice_areas.slice(0, 5).map((p) => <Badge key={p}>{p}</Badge>)}</div>
                    {a.accepts_consults && <span className="mt-auto pt-4 text-sm font-medium text-brand group-hover:underline dark:text-accent">View and request consultation</span>}
                  </Link>
                ))}
              </div>
            ) : (
              <div className="mt-6 flex flex-col items-center rounded-2xl border border-line bg-surface px-6 py-14 text-center">
                <UserRoundSearch className="h-8 w-8 text-muted" />
                <p className="mt-3 font-medium text-ink">No advocate matches these filters yet</p>
                <p className="mt-1 max-w-md text-sm text-ink-2">The directory is new and growing. Try fewer filters, or see the free legal aid options if you cannot afford an advocate.</p>
                <Link href="/individuals" className="mt-3 text-sm font-medium text-brand hover:underline dark:text-accent">Help for individuals</Link>
              </div>
            )}
            <p className="mt-8 rounded-xl border border-line bg-surface-2 px-4 py-3 text-xs leading-relaxed text-ink-2">{res.disclaimer}</p>
          </>
        )}
      </div>
    </Site>
  );
}
