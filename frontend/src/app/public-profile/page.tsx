"use client";

import clsx from "clsx";
import { BadgeCheck, Eye, Globe, Save } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { PlacePicker } from "@/components/PlacePicker";
import { QrCode } from "@/components/QrCode";
import { ReferralCard } from "@/components/ReferralCard";
import { Alert, Badge, Button, Card, Input, Label, PageHeader, Select, Spinner, Textarea } from "@/components/ui";
import { api } from "@/lib/api";
import type { AdvocateOptions, MyProfile } from "@/lib/consult";

type Form = Omit<MyProfile, "slug" | "published" | "declaration_at" | "bar_enrolment_no" | "state_bar_council" | "enrolment_year" | "aor_code" | "verified" | "updated_at">;
interface Resp { profile: MyProfile | null; defaults: Form; options: AdvocateOptions; verified: boolean; declaration: string; disclaimer: string }

export default function PublicProfilePage() {
  const [data, setData] = useState<Resp | null>(null);
  const [f, setF] = useState<Form | null>(null);
  const [saved, setSaved] = useState<MyProfile | null>(null);
  const [declared, setDeclared] = useState(false);
  const [msg, setMsg] = useState<{ tone: "good" | "bad"; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<Resp>("/api/advocate/profile").then((r) => { setData(r); setSaved(r.profile); setF(r.profile ? { ...r.defaults, ...r.profile } : r.defaults); })
      .catch((e) => setMsg({ tone: "bad", text: e.message }));
  }, []);

  if (msg && !data) return <Alert tone="bad">{msg.text}</Alert>;
  if (!data || !f) return <Spinner />;
  const o = data.options;
  const set = <K extends keyof Form>(k: K, v: Form[K]) => setF({ ...f, [k]: v });

  async function save() {
    setBusy(true); setMsg(null);
    try { const p = await api<MyProfile>("/api/advocate/profile", { method: "PUT", json: f }); setSaved(p); setMsg({ tone: "good", text: "Profile saved." }); }
    catch (e) { setMsg({ tone: "bad", text: (e as Error).message }); }
    setBusy(false);
  }
  async function publish(on: boolean) {
    setBusy(true); setMsg(null);
    try {
      if (on) await api<MyProfile>("/api/advocate/profile", { method: "PUT", json: f });
      const p = await api<MyProfile>("/api/advocate/profile/publish", { method: "POST", json: { publish: on, declaration: declared } });
      setSaved(p); setMsg({ tone: "good", text: on ? "Your profile is live in the advocate directory." : "Your profile is hidden from the directory." });
    } catch (e) { setMsg({ tone: "bad", text: (e as Error).message }); }
    setBusy(false);
  }

  return (
    <>
      <PageHeader title="My public profile" subtitle="Your page in the Nyay Apex advocate directory, where people can request a consultation with you."
        actions={saved?.published && <Link href={`/advocate?u=${saved.slug}`} target="_blank" className="inline-flex items-center gap-2 rounded-lg border border-line bg-surface px-3.5 py-2 text-sm font-medium text-ink hover:bg-surface-2"><Eye className="h-4 w-4" />View public page</Link>} />

      <div className="mb-5 flex flex-wrap items-center gap-2">
        {saved?.published ? <Badge tone="good"><Globe className="h-3 w-3" />Live in the directory</Badge> : <Badge>Not published</Badge>}
        {data.verified ? <Badge tone="good"><BadgeCheck className="h-3 w-3" />Bar enrolment verified</Badge>
          : <Badge tone="warn">Bar enrolment not yet verified - you can prepare the profile; it can go live after verification</Badge>}
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card title="Particulars">
            <div className="grid gap-4 sm:grid-cols-2">
              <div><Label>Name as shown</Label><Input value={f.display_name} onChange={(e) => set("display_name", e.target.value)} /></div>
              <div><Label>Designation</Label><Select value={f.designation} onChange={(e) => set("designation", e.target.value)}>{o.designations.map((x) => <option key={x}>{x}</option>)}</Select></div>
              <div className="sm:col-span-2"><Label hint="e.g. LL.B. (Delhi University), LL.M.">Qualifications</Label><Input value={f.qualifications} onChange={(e) => set("qualifications", e.target.value)} /></div>
              <div className="sm:col-span-2"><Label hint={`${f.about.length}/700 · facts only`}>About your practice</Label>
                <Textarea rows={4} maxLength={700} value={f.about} onChange={(e) => set("about", e.target.value)} placeholder="e.g. Practice in criminal trials, bail and appeals before the Delhi High Court and Saket District Courts since 2015." /></div>
              <PlacePicker state={f.state} city={f.city} cityLabel="City / district" onChange={(v) => setF({ ...f, ...v })} />
              <div className="sm:col-span-2"><Label hint="optional">Chamber address</Label><Input value={f.chamber_address} onChange={(e) => set("chamber_address", e.target.value)} /></div>
              <div><Label hint="optional, shown publicly">Public email</Label><Input value={f.public_email} onChange={(e) => set("public_email", e.target.value)} /></div>
              <div><Label hint="optional, shown publicly">Public phone</Label><Input value={f.public_phone} onChange={(e) => set("public_phone", e.target.value)} /></div>
            </div>
          </Card>

          <Card title="Practice and courts">
            <Chips label="Areas of practice (up to 12)" options={o.practice_areas} value={f.practice_areas} onChange={(v) => set("practice_areas", v.slice(0, 12))} />
            <Chips label="Courts" options={o.court_levels} value={f.court_levels} onChange={(v) => set("court_levels", v)} />
            {f.court_levels.includes("High Court") && <Chips label="High Courts" options={o.high_courts} value={f.high_courts} onChange={(v) => set("high_courts", v)} />}
            {f.court_levels.includes("Tribunals") && <Chips label="Tribunals" options={o.tribunals} value={f.tribunals} onChange={(v) => set("tribunals", v)} />}
            <Chips label="Languages" options={o.languages} value={f.languages} onChange={(v) => set("languages", v)} />
          </Card>

          <Card title="Consultations">
            <label className="flex items-center gap-2 text-sm text-ink">
              <input type="checkbox" checked={f.accepts_consults} onChange={(e) => set("accepts_consults", e.target.checked)} className="accent-[var(--brand)]" />Accept consultation requests
            </label>
            <Chips label="How you consult" options={Object.keys(o.consult_modes)} labels={o.consult_modes} value={f.consult_modes} onChange={(v) => set("consult_modes", v)} />
            <div className="mt-2 grid gap-4 sm:grid-cols-2">
              <div><Label hint="shown only to clients you accept">UPI ID for fees</Label><Input value={f.payment_upi} onChange={(e) => set("payment_upi", e.target.value)} placeholder="name@bank" /></div>
              <div><Label hint="optional, https://">Payment link</Label><Input value={f.payment_link} onChange={(e) => set("payment_link", e.target.value)} /></div>
            </div>
            <p className="mt-3 text-xs text-muted">You set the fee for each consultation when you accept it. Clients pay you directly; Nyay Apex takes no share of your fee.</p>
          </Card>

          {msg && <Alert tone={msg.tone}>{msg.text}</Alert>}
          <div className="flex flex-wrap gap-2">
            <Button onClick={save} loading={busy} variant="secondary"><Save className="h-4 w-4" />Save</Button>
            {saved?.published ? <Button variant="ghost" onClick={() => publish(false)} loading={busy}>Hide from directory</Button> : null}
          </div>
        </div>

        <div className="space-y-4">
          <Card title="Publish">
            <p className="text-sm text-ink-2">Bar Council of India Rules (Rule 36) allow advocates to furnish factual particulars only. Ratings, testimonials,
              success claims and words like &ldquo;best&rdquo; or &ldquo;top&rdquo; are not allowed and are rejected when you save.</p>
            <label className="mt-4 flex items-start gap-2 text-sm text-ink">
              <input type="checkbox" checked={declared} onChange={(e) => setDeclared(e.target.checked)} className="mt-1 accent-[var(--brand)]" />
              <span>{data.declaration}</span>
            </label>
            <Button className="mt-4 w-full" disabled={!declared || !data.verified} loading={busy} onClick={() => publish(true)}>
              <Globe className="h-4 w-4" />{saved?.published ? "Update the live profile" : "Publish to the directory"}</Button>
            {!data.verified && <p className="mt-2 text-xs text-warn-ink">Publishing opens once Nyay Apex has verified your Bar enrolment.</p>}
          </Card>
          <p className="text-xs leading-relaxed text-muted">{data.disclaimer}</p>
          {saved?.published && (
            <Card title="Your profile QR code">
              <div className="flex flex-col items-center gap-3 text-center">
                <QrCode value={`https://nyayapex.ai/advocate?u=${saved.slug}`} size={150} file={`nyay-apex-profile-${saved.slug}`} />
                <p className="text-xs text-ink-2">Scanning it opens your page in the directory, where a person can request a consultation.
                  It shows only what you published above.</p>
              </div>
            </Card>
          )}
          <ReferralCard />
        </div>
      </div>
    </>
  );
}

function Chips({ label, options, value, onChange, labels }: { label: string; options: string[]; value: string[]; onChange: (v: string[]) => void; labels?: Record<string, string> }) {
  return (
    <div className="mb-4">
      <Label>{label}</Label>
      <div className="flex flex-wrap gap-1.5">
        {options.map((x) => {
          const on = value.includes(x);
          return (
            <button key={x} type="button" aria-pressed={on} onClick={() => onChange(on ? value.filter((v) => v !== x) : [...value, x])}
              className={clsx("rounded-full border px-3 py-1 text-xs transition", on ? "border-brand bg-brand text-brand-ink" : "border-line text-ink-2 hover:border-brand/40 hover:text-ink")}>
              {labels?.[x] ?? x}
            </button>
          );
        })}
      </div>
    </div>
  );
}
