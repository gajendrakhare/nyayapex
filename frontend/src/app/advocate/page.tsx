"use client";

import { ArrowLeft, BadgeCheck, GraduationCap, Languages, Mail, MapPin, MessagesSquare, Phone, Scale } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { NavyBand, Site } from "@/components/site/Site";
import { Badge, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { courtsLine, type AdvocateCard } from "@/lib/consult";
import { useQueryParam } from "@/lib/hooks";

const MODES: Record<string, string> = { chat: "Chat", phone: "Phone call", video: "Video call", in_person: "At the chamber" };

export default function AdvocateProfilePage() {
  const slug = useQueryParam("u");
  const { user } = useAuth();
  const [a, setA] = useState<AdvocateCard | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    if (!slug) return;
    api<AdvocateCard>(`/api/public/advocates/${encodeURIComponent(slug)}`).then(setA).catch((e) => setError(e.message));
  }, [slug]);

  const consultHref = `/consults/new?advocate=${encodeURIComponent(slug ?? "")}`;
  const cta = user?.onboarded ? consultHref : `/login?view=register&next=${encodeURIComponent(consultHref)}`;

  return (
    <Site>
      <NavyBand>
        <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6">
          <Link href="/advocates" className="inline-flex items-center gap-1 text-sm text-[#cfd8ec] hover:text-white"><ArrowLeft className="h-4 w-4" />All advocates</Link>
          {a && (
            <div className="mt-6 flex flex-col gap-6 sm:flex-row sm:items-center">
              <span className="grid h-20 w-20 shrink-0 place-items-center rounded-full bg-gradient-to-br from-[#173f8a] to-[#0b2d6b] font-display text-3xl font-semibold text-[#e2c25e] ring-4 ring-white/10">
                {a.display_name.replace(/^(adv\.?|advocate)\s+/i, "").charAt(0)}
              </span>
              <div className="flex-1">
                <h1 className="flex flex-wrap items-center gap-2 font-display text-3xl font-semibold text-white sm:text-4xl">{a.display_name}
                  {a.verified && <span className="inline-flex items-center gap-1 rounded-full bg-[#d4af37]/20 px-2.5 py-1 text-xs font-medium text-[#e2c25e]"><BadgeCheck className="h-3.5 w-3.5" />Bar enrolment verified</span>}</h1>
                <p className="mt-1 text-[#cfd8ec]">{a.designation}{a.aor_code ? ` · AOR code ${a.aor_code}` : ""}</p>
              </div>
              {a.accepts_consults && (
                <Link href={cta} className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#d4af37] px-6 py-3 text-sm font-semibold text-[#0b2d6b] shadow-lg shadow-black/25 hover:brightness-105">
                  <MessagesSquare className="h-4 w-4" />Request consultation</Link>
              )}
            </div>
          )}
        </div>
      </NavyBand>

      <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
        {!a && !error && <Spinner />}
        {error && <p className="text-sm text-bad-ink">{error}</p>}
        {a && (
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="space-y-6 lg:col-span-2">
              {a.about && <section className="rounded-2xl border border-line bg-surface p-6"><h2 className="font-display text-xl font-semibold text-ink">Practice</h2><p className="mt-2 whitespace-pre-wrap leading-relaxed text-ink-2">{a.about}</p></section>}
              <section className="rounded-2xl border border-line bg-surface p-6">
                <h2 className="font-display text-xl font-semibold text-ink">Areas of practice</h2>
                <div className="mt-3 flex flex-wrap gap-2">{a.practice_areas.map((p) => <Badge key={p} tone="brand">{p}</Badge>)}</div>
                {courtsLine(a) && <><h3 className="mt-5 text-sm font-semibold text-ink">Courts and tribunals</h3><p className="mt-1 text-sm text-ink-2">{courtsLine(a)}</p></>}
              </section>
              <p className="rounded-xl border border-line bg-surface-2 px-4 py-3 text-xs leading-relaxed text-ink-2">{a.disclaimer}</p>
            </div>
            <aside className="space-y-4">
              <section className="rounded-2xl border border-line bg-surface p-5 text-sm">
                <h2 className="font-semibold text-ink">Particulars</h2>
                <dl className="mt-3 space-y-2.5">
                  {a.bar_enrolment_no && <Row icon={Scale} k="Enrolment" v={`${a.bar_enrolment_no}${a.enrolment_year ? ` (${a.enrolment_year})` : ""}`} />}
                  {a.state_bar_council && <Row icon={BadgeCheck} k="Bar Council" v={a.state_bar_council} />}
                  {a.qualifications && <Row icon={GraduationCap} k="Qualifications" v={a.qualifications} />}
                  {a.languages.length > 0 && <Row icon={Languages} k="Languages" v={a.languages.join(", ")} />}
                  {(a.chamber_address || a.city) && <Row icon={MapPin} k="Chamber" v={a.chamber_address || [a.city, a.state].filter(Boolean).join(", ")} />}
                  {a.public_phone && <Row icon={Phone} k="Phone" v={a.public_phone} />}
                  {a.public_email && <Row icon={Mail} k="Email" v={a.public_email} />}
                </dl>
              </section>
              {a.accepts_consults && (
                <section className="rounded-2xl border border-line bg-surface p-5 text-sm">
                  <h2 className="font-semibold text-ink">Consultation</h2>
                  <p className="mt-1 text-ink-2">Available by {a.consult_modes.map((m) => MODES[m] ?? m).join(", ").toLowerCase()}. The advocate tells you the fee before you pay; you pay the advocate directly.</p>
                  <Link href={cta} className="mt-3 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-brand px-4 py-2.5 font-medium text-brand-ink hover:opacity-90"><MessagesSquare className="h-4 w-4" />Request consultation</Link>
                </section>
              )}
            </aside>
          </div>
        )}
      </div>
    </Site>
  );
}

function Row({ icon: Icon, k, v }: { icon: React.ElementType; k: string; v: string }) {
  return (
    <div className="flex gap-2.5">
      <Icon className="mt-0.5 h-4 w-4 shrink-0 text-accent-ink" />
      <div><dt className="text-xs text-muted">{k}</dt><dd className="text-ink">{v}</dd></div>
    </div>
  );
}
