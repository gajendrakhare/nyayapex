"use client";

import { MessagesSquare, ShieldCheck } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ALL_DISTRICTS } from "@/components/PlacePicker";
import { Alert, Button, Card, Input, Label, PageHeader, Select, Spinner, Textarea } from "@/components/ui";
import { api, type Case } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { AdvocateCard, AdvocateOptions, Consult } from "@/lib/consult";
import { useQueryParam } from "@/lib/hooks";

export default function NewConsultPage() {
  const slug = useQueryParam("advocate");
  const router = useRouter();
  const { user } = useAuth();
  const [adv, setAdv] = useState<AdvocateCard | null>(null);
  const [opts, setOpts] = useState<AdvocateOptions | null>(null);
  const [cases, setCases] = useState<Case[]>([]);
  const [f, setF] = useState({ subject: "", description: "", court_level: "", city: "", preferred_mode: "chat", preferred_time: "", other_party: "", from_case_id: "" });
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!slug) return;
    api<AdvocateCard>(`/api/public/advocates/${encodeURIComponent(slug)}`).then(setAdv).catch((e) => setError(e.message));
    api<AdvocateOptions>("/api/public/advocates/options").then(setOpts).catch(() => {});
  }, [slug]);
  useEffect(() => { if (user?.features.includes("personal")) api<Case[]>("/api/cases").then(setCases).catch(() => {}); }, [user]);

  function pickCase(id: string) {
    const c = cases.find((x) => String(x.id) === id);
    setF({ ...f, from_case_id: id, subject: f.subject || (c ? c.title : ""), other_party: f.other_party || (c?.details?.other_party ?? ""),
      city: f.city || (c?.details?.city ?? ""), description: f.description || (c?.details?.summary ?? "") });
  }

  async function send() {
    if (f.subject.trim().length < 4) { setError("Write a short subject (at least 4 letters)."); return; }
    setSaving(true); setError(null);
    try {
      const c = await api<Consult>("/api/consults", { method: "POST", json: { ...f, advocate_slug: slug, from_case_id: f.from_case_id ? Number(f.from_case_id) : null } });
      router.replace(`/consults?id=${c.id}`);
    } catch (e) { setError((e as Error).message); setSaving(false); }
  }

  if (!slug) return <Alert tone="bad">Choose an advocate from the directory first.</Alert>;
  if (!adv && !error) return <Spinner />;

  return (
    <>
      <PageHeader title="Request a consultation" subtitle={adv ? `With ${adv.display_name}${adv.city ? `, ${adv.city}` : ""}` : ""} />
      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <div className="space-y-4">
            {cases.length > 0 && (
              <div><Label hint="optional">This is about my case</Label>
                <Select value={f.from_case_id} onChange={(e) => pickCase(e.target.value)}>
                  <option value="">Not one of my saved cases</option>{cases.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
                </Select></div>
            )}
            <div><Label>Subject</Label><Input value={f.subject} onChange={(e) => setF({ ...f, subject: e.target.value })} placeholder="e.g. Bail in a theft FIR, or a cheque bounce notice" /></div>
            <div><Label hint="what happened and what you want to know">Details</Label>
              <Textarea rows={6} value={f.description} onChange={(e) => setF({ ...f, description: e.target.value })} placeholder="Do not include passwords or bank details." /></div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div><Label hint="optional">Court</Label>
                <Select value={f.court_level} onChange={(e) => setF({ ...f, court_level: e.target.value })}>
                  <option value="">Not sure / not in court</option>{opts?.court_levels.map((x) => <option key={x}>{x}</option>)}
                </Select></div>
              <div><Label hint="optional">City / district</Label><Input value={f.city} list="consult-districts" maxLength={80} onChange={(e) => setF({ ...f, city: e.target.value })} />
                <datalist id="consult-districts">{ALL_DISTRICTS.map((d) => <option key={d} value={d} />)}</datalist></div>
              <div><Label>How would you like to talk?</Label>
                <Select value={f.preferred_mode} onChange={(e) => setF({ ...f, preferred_mode: e.target.value })}>
                  {(adv?.consult_modes.length ? adv.consult_modes : ["chat"]).map((m) => <option key={m} value={m}>{opts?.consult_modes[m] ?? m}</option>)}
                </Select></div>
              <div><Label hint="optional">Preferred time</Label><Input value={f.preferred_time} onChange={(e) => setF({ ...f, preferred_time: e.target.value })} placeholder="e.g. weekday evenings" /></div>
              <div className="sm:col-span-2"><Label hint="lets the advocate check for a conflict of interest">Other party</Label>
                <Input value={f.other_party} onChange={(e) => setF({ ...f, other_party: e.target.value })} placeholder="Name of the person or company on the other side" /></div>
            </div>
            {error && <Alert tone="bad">{error}</Alert>}
            <Button onClick={send} loading={saving}><MessagesSquare className="h-4 w-4" />Send request</Button>
          </div>
        </Card>
        <Card title={<span className="flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-good-ink" />How it works</span>}>
          <ol className="list-decimal space-y-2 pl-4 text-sm text-ink-2">
            <li>The advocate accepts or declines, and tells you the fee and time.</li>
            <li>You pay the advocate directly (UPI or their link). Nyay Apex takes no part of the fee.</li>
            <li>Talk by chat here, or by phone or video as agreed.</li>
            <li>Share papers only if you want to. Only this advocate sees them, and you can stop sharing any time.</li>
            <li>If you decide to engage the advocate, approve the handover and your case becomes their matter; you follow it in your portal.</li>
          </ol>
        </Card>
      </div>
    </>
  );
}
