"use client";

import clsx from "clsx";
import {
  ArrowRightLeft, CalendarClock, Check, CircleX, ExternalLink, FileText, Handshake, IndianRupee, MessagesSquare, Send, Share2, UserRoundSearch, X,
} from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { Alert, Badge, Button, Card, Empty, Input, Label, PageHeader, Select, Spinner, Textarea, fmtDate } from "@/components/ui";
import { api, download } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { STATUS_LABEL, STATUS_TONE, type Consult } from "@/lib/consult";
import { useQueryParam } from "@/lib/hooks";

const fmtTime = (d: string | null | undefined) => (d ? new Date(d).toLocaleString("en-IN", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "");

export default function ConsultsPage() {
  const { user } = useAuth();
  const router = useRouter();
  const openId = Number(useQueryParam("id")) || null;
  const [list, setList] = useState<Consult[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(() => { api<Consult[]>("/api/consults").then(setList).catch((e) => setError(e.message)); }, []);
  useEffect(() => { load(); }, [load]);
  const isAdvocate = !!user?.features.includes("advocate_profile");

  return (
    <>
      <PageHeader title="Consultations"
        subtitle={isAdvocate ? "Requests from people who found you in the advocate directory. Agree the fee and time, talk, and take a case on with the client's consent."
          : "Your consultations with advocates: fee, time, messages and the papers you chose to share."}
        actions={!isAdvocate && <Link href="/advocates" className="inline-flex items-center gap-2 rounded-lg bg-brand px-4 py-2 text-sm font-medium text-brand-ink hover:opacity-90"><UserRoundSearch className="h-4 w-4" />Find an advocate</Link>} />
      {error && <Alert tone="bad">{error}</Alert>}
      {!list && !error && <Spinner />}
      {list && (list.length ? (
        <div className="grid gap-6 lg:grid-cols-[22rem_1fr]">
          <Card pad={false} className="h-fit">
            <ul className="divide-y divide-line">
              {list.map((c) => (
                <li key={c.id}>
                  <button onClick={() => router.replace(`/consults?id=${c.id}`)}
                    className={clsx("w-full px-4 py-3 text-left hover:bg-surface-2/60", openId === c.id && "bg-surface-2")}>
                    <div className="flex items-center justify-between gap-2">
                      <span className="truncate text-sm font-medium text-ink">{c.subject}</span>
                      <Badge tone={STATUS_TONE[c.status]}>{STATUS_LABEL[c.status]}</Badge>
                    </div>
                    <div className="mt-0.5 text-xs text-muted">{c.role === "advocate" ? c.client.name : c.advocate.name} · {fmtDate(c.updated_at)}</div>
                  </button>
                </li>
              ))}
            </ul>
          </Card>
          <div>{openId ? <Detail key={openId} id={openId} onChanged={load} /> : <Card><Empty icon={MessagesSquare} title="Pick a consultation" /></Card>}</div>
        </div>
      ) : (
        <Card><Empty icon={MessagesSquare} title="No consultations yet">
          {isAdvocate ? <>Publish your profile under <Link href="/public-profile" className="text-brand underline dark:text-accent">My public profile</Link> to receive requests.</>
            : <>Find a verified advocate in the <Link href="/advocates" className="text-brand underline dark:text-accent">directory</Link> and request a consultation.</>}
        </Empty></Card>
      ))}
    </>
  );
}

function Detail({ id, onChanged }: { id: number; onChanged: () => void }) {
  const [c, setC] = useState<Consult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(() => { api<Consult>(`/api/consults/${id}`).then((x) => { setC(x); setError(null); }).catch((e) => setError(e.message)); }, [id]);
  useEffect(() => {
    load();
    const t = setInterval(load, 15000);  // new messages without reloading
    return () => clearInterval(t);
  }, [load]);

  async function act(path: string, json?: unknown) {
    setError(null);
    try { setC(await api<Consult>(`/api/consults/${id}${path}`, { method: "POST", json: json ?? {} })); onChanged(); }
    catch (e) { setError((e as Error).message); }
  }

  if (error && !c) return <Alert tone="bad">{error}</Alert>;
  if (!c) return <Spinner />;
  const adv = c.role === "advocate";
  const open = !["declined", "cancelled"].includes(c.status);

  return (
    <div className="space-y-4">
      <Card>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-ink">{c.subject}</h2>
            <p className="mt-0.5 text-sm text-ink-2">{adv ? <>Client: <b>{c.client.name}</b></> : <>Advocate: <b>{c.advocate.name}</b></>} · requested {fmtDate(c.created_at)}</p>
          </div>
          <Badge tone={STATUS_TONE[c.status]}>{STATUS_LABEL[c.status]}</Badge>
        </div>
        <dl className="mt-4 grid gap-x-6 gap-y-2 text-sm sm:grid-cols-2">
          {c.court_level && <Item k="Court" v={c.court_level} />}
          {c.city && <Item k="City" v={c.city} />}
          <Item k="Preferred" v={[c.preferred_mode.replace("_", " "), c.preferred_time].filter(Boolean).join(" · ")} />
          {c.other_party && <Item k="Other party" v={c.other_party} />}
          {c.fee_inr != null && <Item k="Fee" v={`Rs ${c.fee_inr.toLocaleString("en-IN")}`} />}
          {c.scheduled_at && <Item k="Time" v={fmtTime(c.scheduled_at)} />}
          {adv && (c.client.phone || c.client.email) && <Item k="Client contact" v={[c.client.phone, c.client.email].filter(Boolean).join(" · ")} />}
          {!adv && (c.advocate.phone || c.advocate.email) && <Item k="Advocate contact" v={[c.advocate.phone, c.advocate.email].filter(Boolean).join(" · ")} />}
        </dl>
        {c.description && <p className="mt-4 whitespace-pre-wrap rounded-lg bg-surface-2 p-3 text-sm text-ink-2">{c.description}</p>}
        {c.advocate_note && <p className="mt-3 text-sm text-ink"><b>Advocate&apos;s note:</b> {c.advocate_note}</p>}
        {c.meeting_link && <a href={c.meeting_link} target="_blank" rel="noopener noreferrer" className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-brand hover:underline dark:text-accent"><ExternalLink className="h-4 w-4" />Join the call</a>}
      </Card>

      {error && <Alert tone="bad">{error}</Alert>}
      {adv ? <AdvocateActions c={c} act={act} /> : <ClientActions c={c} act={act} />}

      <Papers c={c} act={act} setC={setC} />
      {open && <Chat c={c} act={act} />}
      {c.messages && c.messages.length > 0 && !open && <Chat c={c} act={act} readOnly />}
      <p className="text-xs text-muted">Nyay Apex does not take any share of the advocate&apos;s fee. Advice given in a consultation is the advocate&apos;s own; AI is not used in these conversations.</p>
    </div>
  );
}

const Item = ({ k, v }: { k: string; v: string }) => <div><dt className="text-xs text-muted">{k}</dt><dd className="text-ink">{v}</dd></div>;

type Act = (path: string, json?: unknown) => Promise<void>;

function AdvocateActions({ c, act }: { c: Consult; act: Act }) {
  const [f, setF] = useState({ fee_inr: c.fee_inr != null ? String(c.fee_inr) : "", scheduled_at: c.scheduled_at ? c.scheduled_at.slice(0, 16) : "", meeting_link: c.meeting_link ?? "", note: c.advocate_note ?? "" });
  const body = (action: string) => ({ action, fee_inr: f.fee_inr ? Number(f.fee_inr) : null, scheduled_at: f.scheduled_at || null, meeting_link: f.meeting_link, note: f.note });

  if (c.status === "requested" || (c.status === "accepted" && !c.client_paid)) return (
    <Card title={c.status === "requested" ? "Respond to the request" : "Change fee or time"}>
      <div className="grid gap-4 sm:grid-cols-2">
        <div><Label hint="paid to you directly">Consultation fee (Rs)</Label><Input inputMode="numeric" value={f.fee_inr} onChange={(e) => setF({ ...f, fee_inr: e.target.value.replace(/\D/g, "") })} placeholder="0 for no fee" /></div>
        <div><Label hint="optional">Date and time</Label><Input type="datetime-local" value={f.scheduled_at} onChange={(e) => setF({ ...f, scheduled_at: e.target.value })} /></div>
        <div className="sm:col-span-2"><Label hint="optional, https://">Call link (Meet / Zoom)</Label><Input value={f.meeting_link} onChange={(e) => setF({ ...f, meeting_link: e.target.value })} /></div>
        <div className="sm:col-span-2"><Label hint="optional">Note to the client</Label><Textarea rows={2} value={f.note} onChange={(e) => setF({ ...f, note: e.target.value })} /></div>
      </div>
      <p className="mt-3 text-xs text-muted">Before accepting, check that you have not acted for the other party ({c.other_party || "not given"}).</p>
      <div className="mt-4 flex flex-wrap gap-2">
        <Button onClick={() => act("/respond", body("accept"))}><Check className="h-4 w-4" />{c.status === "requested" ? "Accept" : "Update"}</Button>
        {c.status === "requested" && <Button variant="secondary" onClick={() => act("/respond", body("decline"))}><X className="h-4 w-4" />Decline</Button>}
        {c.status === "accepted" && <Button variant="ghost" onClick={() => act("/status", { action: "cancel" })}>Cancel consultation</Button>}
      </div>
    </Card>
  );
  return (
    <Card title="Next steps">
      <div className="flex flex-wrap gap-2">
        {c.status === "accepted" && c.client_paid && !c.payment_confirmed && (
          <Button onClick={() => act("/status", { action: "confirm_payment" })}><IndianRupee className="h-4 w-4" />Confirm fee received{c.payment_ref ? ` (ref ${c.payment_ref})` : ""}</Button>)}
        {["accepted", "paid"].includes(c.status) && <Button variant="secondary" onClick={() => act("/status", { action: "complete" })}><Check className="h-4 w-4" />Mark consultation complete</Button>}
        {["accepted", "paid", "completed"].includes(c.status) && !c.handover_proposed && !c.matter_id && (
          <Button variant="secondary" onClick={() => act("/handover/propose")}><Handshake className="h-4 w-4" />Offer to take on the case</Button>)}
        {c.handover_proposed && !c.matter_id && <Badge tone="warn">Waiting for the client to approve the handover</Badge>}
        {c.matter_id && <Link href={`/matter?id=${c.matter_id}`} className="inline-flex items-center gap-2 rounded-lg bg-brand px-4 py-2 text-sm font-medium text-brand-ink"><ArrowRightLeft className="h-4 w-4" />Open the matter</Link>}
        {["declined", "cancelled"].includes(c.status) && <span className="text-sm text-ink-2">This consultation is closed.</span>}
      </div>
    </Card>
  );
}

function ClientActions({ c, act }: { c: Consult; act: Act }) {
  const [ref, setRef] = useState("");
  return (
    <>
      {c.status === "requested" && (
        <Card><div className="flex flex-wrap items-center justify-between gap-3"><span className="text-sm text-ink-2">Waiting for {c.advocate.name} to respond. You will get a notification.</span>
          <Button variant="ghost" onClick={() => act("/status", { action: "cancel" })}><CircleX className="h-4 w-4" />Cancel request</Button></div></Card>
      )}
      {c.status === "accepted" && (
        <Card title={<span className="flex items-center gap-2"><IndianRupee className="h-4 w-4 text-accent-ink" />Fee</span>}>
          {c.fee_inr ? (
            <>
              <p className="text-sm text-ink">Pay <b>Rs {c.fee_inr.toLocaleString("en-IN")}</b> directly to the advocate:</p>
              <div className="mt-2 space-y-1 text-sm">
                {c.payment?.upi && <div>UPI: <span className="font-mono font-medium text-ink">{c.payment.upi}</span></div>}
                {c.payment?.link && <a href={c.payment.link} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 font-medium text-brand hover:underline dark:text-accent"><ExternalLink className="h-4 w-4" />Payment link</a>}
                {!c.payment?.upi && !c.payment?.link && <div className="text-ink-2">Ask the advocate in the chat how to pay.</div>}
              </div>
              {c.client_paid ? <p className="mt-3 text-sm text-good-ink">You marked this as paid{c.payment_ref ? ` (ref ${c.payment_ref})` : ""}. The advocate will confirm.</p> : (
                <div className="mt-3 flex flex-col gap-2 sm:flex-row">
                  <Input value={ref} onChange={(e) => setRef(e.target.value)} placeholder="UPI / transaction reference (optional)" />
                  <Button onClick={() => act("/paid", { payment_ref: ref })}><Check className="h-4 w-4" />I have paid</Button>
                </div>
              )}
            </>
          ) : <p className="text-sm text-ink-2">The advocate has not set a fee for this consultation.</p>}
          {c.scheduled_at && <p className="mt-3 flex items-center gap-1.5 text-sm text-ink"><CalendarClock className="h-4 w-4 text-accent-ink" />{fmtTime(c.scheduled_at)}</p>}
        </Card>
      )}
      {c.handover_proposed && !c.matter_id && (
        <Card title={<span className="flex items-center gap-2"><Handshake className="h-4 w-4 text-accent-ink" />{c.advocate.name} offered to take on your case</span>}>
          <p className="text-sm text-ink-2">If you approve, your case and the papers you shared here are copied into {c.advocate.name}&apos;s matters, and you can follow it under
            My matters. Agree the professional fee and sign a vakalatnama with the advocate as usual.</p>
          <Button className="mt-3" onClick={() => act("/handover/approve")}><Handshake className="h-4 w-4" />Approve handover</Button>
        </Card>
      )}
      {c.matter_id && (
        <Card><div className="flex flex-wrap items-center justify-between gap-3"><span className="text-sm text-ink">Your case is now with {c.advocate.name}.</span>
          <Link href={`/portal/matter?id=${c.matter_id}`} className="inline-flex items-center gap-2 rounded-lg bg-brand px-4 py-2 text-sm font-medium text-brand-ink"><ArrowRightLeft className="h-4 w-4" />Follow it in My matters</Link></div></Card>
      )}
    </>
  );
}

interface MyPaper { id: number; filename: string; status: string; case_id: number | null }

function Papers({ c, act, setC }: { c: Consult; act: Act; setC: (c: Consult) => void }) {
  const [mine, setMine] = useState<MyPaper[]>([]);
  const [pick, setPick] = useState("");
  const client = c.role === "client";
  const open = !["declined", "cancelled", "engaged"].includes(c.status);
  useEffect(() => { if (client && open) api<MyPaper[]>("/api/documents").then(setMine).catch(() => {}); }, [client, open]);
  const shared = new Set((c.documents ?? []).map((d) => d.document_id));

  async function unshare(shareId: number) {
    try { setC(await api<Consult>(`/api/consults/${c.id}/share/${shareId}`, { method: "DELETE" })); } catch { /* keeps the list as it was */ }
  }

  if (!client && !(c.documents ?? []).length) return null;
  return (
    <Card title={<span className="flex items-center gap-2"><FileText className="h-4 w-4 text-accent-ink" />{client ? "Papers you shared" : "Papers shared by the client"}</span>}>
      {(c.documents ?? []).length ? (
        <ul className="divide-y divide-line">
          {c.documents!.map((d) => (
            <li key={d.share_id} className="flex items-center gap-3 py-2">
              <FileText className="h-4 w-4 text-muted" />
              <button onClick={() => download(`/api/consults/${c.id}/documents/${d.document_id}/file`, d.filename)} className="min-w-0 flex-1 truncate text-left text-sm text-brand hover:underline dark:text-accent">{d.filename}</button>
              <span className="text-xs text-muted">{fmtDate(d.shared_at)}</span>
              {client && open && <button onClick={() => unshare(d.share_id)} className="text-xs text-muted hover:text-bad-ink">Stop sharing</button>}
            </li>
          ))}
        </ul>
      ) : <p className="text-sm text-ink-2">Nothing shared yet.</p>}
      {client && open && (
        <div className="mt-4 flex flex-col gap-2 sm:flex-row">
          <Select value={pick} onChange={(e) => setPick(e.target.value)}>
            <option value="">Choose one of your papers…</option>
            {mine.filter((m) => m.status === "done" && !shared.has(m.id)).map((m) => <option key={m.id} value={m.id}>{m.filename}</option>)}
          </Select>
          <Button variant="secondary" disabled={!pick} onClick={() => { act("/share", { document_id: Number(pick) }); setPick(""); }}><Share2 className="h-4 w-4" />Share with the advocate</Button>
        </div>
      )}
      {client && open && <p className="mt-2 text-xs text-muted">Only this advocate can open shared papers, and every opening is logged. Upload new papers under Understand a document or My cases.</p>}
    </Card>
  );
}

function Chat({ c, act, readOnly }: { c: Consult; act: Act; readOnly?: boolean }) {
  const [text, setText] = useState("");
  return (
    <Card title={<span className="flex items-center gap-2"><MessagesSquare className="h-4 w-4 text-accent-ink" />Messages</span>}>
      <div className="max-h-96 space-y-2 overflow-y-auto">
        {(c.messages ?? []).length ? c.messages!.map((m) => (
          <div key={m.id} className={clsx("flex", m.mine ? "justify-end" : "justify-start")}>
            <div className={clsx("max-w-[80%] rounded-2xl px-3.5 py-2 text-sm", m.mine ? "bg-brand text-brand-ink" : "bg-surface-2 text-ink")}>
              <div className="whitespace-pre-wrap">{m.text}</div>
              <div className={clsx("mt-0.5 text-[10px]", m.mine ? "text-brand-ink/70" : "text-muted")}>{fmtTime(m.created_at)}</div>
            </div>
          </div>
        )) : <p className="text-sm text-ink-2">No messages yet.</p>}
      </div>
      {!readOnly && (
        <form className="mt-3 flex gap-2" onSubmit={(e) => { e.preventDefault(); if (text.trim()) { act("/messages", { text }); setText(""); } }}>
          <Textarea rows={1} value={text} onChange={(e) => setText(e.target.value)} placeholder="Write a message" className="min-h-10 flex-1"
            onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); if (text.trim()) { act("/messages", { text }); setText(""); } } }} />
          <Button type="submit" disabled={!text.trim()}><Send className="h-4 w-4" /></Button>
        </form>
      )}
    </Card>
  );
}
