"use client";

import clsx from "clsx";
import { AlertTriangle, BookOpen, ExternalLink, Landmark, MapPin, Scale } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Alert, Badge, Card, Input, PageHeader, Spinner } from "@/components/ui";
import { api } from "@/lib/api";

interface Law { code: string; text: string; available: boolean }
interface State {
  code: string; name: string; name_hi: string; high_court: { name: string; url: string }; district_portal: string | null;
  language: string; courts: string[]; complexes?: { name: string; districts: string[] }[]; jurisdiction: string[];
  laws: Law[]; rules: string[]; verify: string[]; districts: { name: string; site: string | null }[];
}
interface Guide { checked_on: string; ecourts: string; efiling: string; common: string[]; states: State[] }

const KEY = "nyay.guideState";

export default function DistrictGuidePage() {
  const [g, setG] = useState<Guide | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [code, setCode] = useState("DL");
  const [q, setQ] = useState("");

  useEffect(() => {
    const saved = localStorage.getItem(KEY);
    if (saved) setCode(saved);
    api<Guide>("/api/law/practice").then(setG).catch((e) => setError(e.message));
  }, []);

  const pick = (c: string) => { setCode(c); setQ(""); localStorage.setItem(KEY, c); };
  const st = g?.states.find((s) => s.code === code);
  const districts = (st?.districts ?? []).filter((d) => !q || d.name.toLowerCase().includes(q.toLowerCase()));

  return (
    <>
      <PageHeader title="District Courts Guide" subtitle="Delhi, UP, Haryana, Uttarakhand, Punjab, Chandigarh, Gujarat, Madhya Pradesh, Maharashtra and Goa: the courts, the State laws and rules, and the official district court websites. Figures that change by notification are marked to verify." />
      {error && <Alert tone="bad">{error}</Alert>}
      {!g ? <div className="flex justify-center py-16"><Spinner /></div> : (
        <>
          <div className="mb-5 flex flex-wrap gap-2">
            {g.states.map((s) => (
              <button key={s.code} type="button" onClick={() => pick(s.code)}
                className={clsx("rounded-lg border px-4 py-2 text-sm font-medium", code === s.code ? "border-brand bg-brand text-white" : "border-line text-ink-2 hover:bg-surface-2")}>
                {s.name} <span className="opacity-70">· {s.name_hi}</span>
              </button>
            ))}
          </div>

          {st && (
            <div className="grid gap-6 xl:grid-cols-[1fr_22rem]">
              <div className="space-y-6">
                <Card title={<span className="flex items-center gap-2"><Landmark className="h-4 w-4 text-muted" />Courts</span>}>
                  <p className="text-sm text-ink">
                    High Court: <a href={st.high_court.url} target="_blank" rel="noreferrer" className="font-medium text-brand hover:underline dark:text-accent">{st.high_court.name}</a>
                  </p>
                  <p className="mt-1 text-sm text-ink-2">{st.language}</p>
                  <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-ink">{st.courts.map((c, i) => <li key={i}>{c}</li>)}</ul>
                  {st.complexes && (
                    <div className="mt-4">
                      <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">Court complexes</div>
                      <div className="grid gap-2 sm:grid-cols-2">
                        {st.complexes.map((c) => (
                          <div key={c.name} className="rounded-lg border border-line px-3 py-2 text-sm">
                            <div className="font-medium text-ink">{c.name}</div>
                            <div className="text-xs text-ink-2">{c.districts.join(", ")}</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </Card>

                <Card title={<span className="flex items-center gap-2"><Scale className="h-4 w-4 text-muted" />Jurisdiction</span>}>
                  <ul className="list-disc space-y-1.5 pl-5 text-sm text-ink">{st.jurisdiction.map((c, i) => <li key={i}>{c}</li>)}</ul>
                </Card>

                <Card title={<span className="flex items-center gap-2"><BookOpen className="h-4 w-4 text-muted" />State laws and rules</span>}>
                  <ul className="divide-y divide-line">
                    {st.laws.map((l) => (
                      <li key={l.code + l.text} className="flex flex-wrap items-center gap-2 py-2 text-sm">
                        <span className="min-w-0 flex-1 text-ink">{l.text}</span>
                        {l.available
                          ? <Link href={`/law?code=${l.code}`} className="text-xs font-medium text-brand hover:underline dark:text-accent">Read bare act</Link>
                          : <Badge tone="warn">text not added yet</Badge>}
                      </li>
                    ))}
                  </ul>
                  <div className="mt-4 text-xs font-semibold uppercase tracking-wide text-muted">Practice rules</div>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-ink">{st.rules.map((r, i) => <li key={i}>{r}</li>)}</ul>
                  <p className="mt-3 text-xs text-muted">Central Acts used every day in district courts (CPC with its Orders, Contract Act, TPA, NI Act, BNS / BNSS / BSA and others) are in <Link href="/law" className="text-brand hover:underline dark:text-accent">Bare Acts</Link>.</p>
                </Card>

                <Card title={<span className="flex items-center gap-2"><AlertTriangle className="h-4 w-4 text-warn-ink" />Verify before relying</span>}>
                  <ul className="list-disc space-y-1 pl-5 text-sm text-ink">{st.verify.map((v, i) => <li key={i}>{v}</li>)}</ul>
                  <p className="mt-2 text-xs text-muted">These change by notification. Check the High Court / district court website for the current figure.</p>
                </Card>

                <Card title="Every district court matter">
                  <ul className="list-disc space-y-1.5 pl-5 text-sm text-ink">{g.common.map((c, i) => <li key={i}>{c}</li>)}</ul>
                  <div className="mt-3 flex flex-wrap gap-3 text-sm">
                    <a href={g.ecourts} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-brand hover:underline dark:text-accent">eCourts case status <ExternalLink className="h-3.5 w-3.5" /></a>
                    <a href={g.efiling} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-brand hover:underline dark:text-accent">e-Filing <ExternalLink className="h-3.5 w-3.5" /></a>
                    <Link href="/drafting" className="inline-flex items-center gap-1 text-brand hover:underline dark:text-accent">District drafting formats</Link>
                  </div>
                </Card>
              </div>

              <Card pad={false} title={<span className="flex items-center gap-2"><MapPin className="h-4 w-4 text-muted" />Districts ({st.districts.length})</span>}>
                <div className="border-b border-line p-2"><Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Find a district…" /></div>
                <ul className="max-h-[40rem] divide-y divide-line overflow-y-auto">
                  {districts.map((d) => (
                    <li key={d.name} className="flex items-center justify-between gap-2 px-4 py-2 text-sm">
                      <span className="text-ink">{d.name}</span>
                      <a href={d.site ?? g.ecourts} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-xs text-brand hover:underline dark:text-accent">
                        {d.site ? "Court website" : "eCourts"} <ExternalLink className="h-3 w-3" />
                      </a>
                    </li>
                  ))}
                </ul>
                <p className="border-t border-line px-4 py-2 text-[11px] text-muted">Websites checked on {g.checked_on}. Cause lists, orders and notices are published there.</p>
              </Card>
            </div>
          )}
        </>
      )}
    </>
  );
}
