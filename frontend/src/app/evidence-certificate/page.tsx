"use client";

import { Download, FileDown, FilePlus2, Fingerprint, Trash2 } from "lucide-react";
import { useRef, useState } from "react";
import { Alert, Button, Card, Input, Label, PageHeader, Select, Textarea } from "@/components/ui";
import { postDownload } from "@/lib/api";

// Section 63(4)(c) BSA and THE SCHEDULE (Gazette of India, Act 47 of 2023): Part A by the party, Part B by the expert.
const SOURCES: [string, string][] = [["computer", "Computer / Storage Media"], ["dvr", "DVR"], ["mobile", "Mobile"], ["flash", "Flash Drive"],
  ["cd", "CD/DVD"], ["server", "Server"], ["cloud", "Cloud"], ["other", "Other"]];
const CONTROL: [string, string][] = [["owned", "Owned"], ["maintained", "Maintained"], ["managed", "Managed"], ["operated", "Operated"]];
const MAX_HASH = 1024 ** 3; // the browser reads the whole file to work out the hash; larger files are hashed on the computer itself

type Person = { name: string; relation: string; parent: string; capacity: string; address: string; designation: string; place: string; control: string[] };
type Rec = { id: number; name: string; size: number | null; modified: string; sha256: string; sha1: string; md5: string;
  other_alg: string; other_value: string; entered: boolean; busy?: boolean; note?: string };

const blankPerson: Person = { name: "", relation: "", parent: "", capacity: "", address: "", designation: "", place: "", control: [] };
let nextId = 1;

function hex(buf: ArrayBuffer) {
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

function stamp(d: Date) {
  const p = (n: number) => String(n).padStart(2, "0");
  return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${d.getFullYear()} ${p(d.getHours())}:${p(d.getMinutes())}`;
}

function istNow() {
  const d = new Date(Date.now() + (330 + new Date().getTimezoneOffset()) * 60000);
  return `${stamp(d)} IST`;
}

function size(n: number | null) {
  if (n == null) return "";
  if (n >= 1024 ** 3) return `${(n / 1024 ** 3).toFixed(2)} GB`;
  if (n >= 1024 ** 2) return `${(n / 1024 ** 2).toFixed(2)} MB`;
  return `${(n / 1024).toFixed(1)} KB`;
}

function PersonFields({ p, set, expert }: { p: Person; set: (v: Partial<Person>) => void; expert?: boolean }) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      <div><Label>Name</Label><Input value={p.name} onChange={(e) => set({ name: e.target.value })} /></div>
      {expert && <div><Label hint="e.g. Examiner of Electronic Evidence">Designation</Label><Input value={p.designation} onChange={(e) => set({ designation: e.target.value })} /></div>}
      <div><Label>Son / daughter / spouse of</Label>
        <div className="flex gap-2">
          <Select value={p.relation} onChange={(e) => set({ relation: e.target.value })} className="w-36">
            <option value="">S/D/Spouse of</option><option value="son">Son of</option><option value="daughter">Daughter of</option><option value="spouse">Spouse of</option>
          </Select>
          <Input value={p.parent} onChange={(e) => set({ parent: e.target.value })} placeholder="Name" />
        </div>
      </div>
      <div className="sm:col-span-2"><Label>Address</Label>
        <div className="flex gap-2">
          <Select value={p.capacity} onChange={(e) => set({ capacity: e.target.value })} className="w-40">
            <option value="">Residing/employed at</option><option value="residing">Residing at</option><option value="employed">Employed at</option>
          </Select>
          <Input value={p.address} onChange={(e) => set({ address: e.target.value })} />
        </div>
      </div>
      {expert && <div><Label hint="if different">Place of signing</Label><Input value={p.place} onChange={(e) => set({ place: e.target.value })} /></div>}
    </div>
  );
}

function Ticks({ items, value, set }: { items: [string, string][]; value: string[]; set: (v: string[]) => void }) {
  return (
    <div className="flex flex-wrap gap-x-5 gap-y-2 text-sm text-ink">
      {items.map(([k, label]) => (
        <label key={k} className="flex items-center gap-2">
          <input type="checkbox" className="accent-[var(--brand)]" checked={value.includes(k)}
            onChange={(e) => set(e.target.checked ? [...value, k] : value.filter((x) => x !== k))} />{label}
        </label>
      ))}
    </div>
  );
}

export default function EvidenceCertificatePage() {
  const [court, setCourt] = useState({ court: "", case_title: "", case_no: "" });
  const [party, setParty] = useState<Person>(blankPerson);
  const [expert, setExpert] = useState<Person>(blankPerson);
  const [device, setDevice] = useState({ sources: [] as string[], other_source: "", make_model: "", color: "", serial: "", device_id: "", other_info: "" });
  const [files, setFiles] = useState<Rec[]>([]);
  const [partB, setPartB] = useState(true);
  const [place, setPlace] = useState("");
  const [date, setDate] = useState("");
  const [computedAt, setComputedAt] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<"" | "docx" | "pdf">("");
  const picker = useRef<HTMLInputElement>(null);

  const patch = (id: number, v: Partial<Rec>) => setFiles((fs) => fs.map((f) => (f.id === id ? { ...f, ...v } : f)));

  async function addFiles(list: FileList | null) {
    if (!list) return;
    for (const file of Array.from(list)) {
      const id = nextId++;
      const rec: Rec = { id, name: file.name, size: file.size, modified: stamp(new Date(file.lastModified)), sha256: "", sha1: "", md5: "",
        other_alg: "", other_value: "", entered: false, busy: file.size <= MAX_HASH };
      if (file.size > MAX_HASH) {
        rec.entered = true;
        rec.note = "Too large to hash in the browser: work out the SHA-256 on the computer (see below) and paste it here.";
      }
      setFiles((fs) => [...fs, rec]);
      if (file.size > MAX_HASH) continue;
      try {
        const buf = await file.arrayBuffer();
        const [s256, s1] = await Promise.all([crypto.subtle.digest("SHA-256", buf), crypto.subtle.digest("SHA-1", buf)]);
        patch(id, { sha256: hex(s256), sha1: hex(s1), busy: false });
        setComputedAt(istNow());
      } catch {
        patch(id, { busy: false, entered: true, note: "The browser could not read this file. Work out the hash on the computer and paste it here." });
      }
    }
    if (picker.current) picker.current.value = "";
  }

  async function download(fmt: "docx" | "pdf") {
    setError(null);
    setBusy(fmt);
    try {
      await postDownload("/api/evidence/certificate", {
        ...court, party, expert, device, part_b: partB, place, date, computed_at: computedAt, fmt,
        files: files.map((f) => ({ name: f.name, size: f.size, modified: f.modified, sha256: f.sha256, sha1: f.sha1, md5: f.md5,
          other_alg: f.other_alg, other_value: f.other_value, entered: f.entered })),
      }, `Certificate under section 63 BSA.${fmt}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not make the certificate.");
    } finally {
      setBusy("");
    }
  }

  const hashing = files.some((f) => f.busy);

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      <PageHeader title="Electronic evidence certificate"
        subtitle="Certificate under section 63(4)(c) of the Bharatiya Sakshya Adhiniyam, 2023, in the form in THE SCHEDULE: Part A (party), Part B (expert) and the hash report." />

      <Alert tone="info">
        Section 63(4) needs this certificate along with the electronic record <b>each time</b> it is submitted for admission, signed by the person in
        charge of the device or the activity <b>and an expert</b>. Under section 39(2), the Examiner of Electronic Evidence under section 79A of the
        Information Technology Act, 2000 is an expert. Your files are not uploaded: the hash values are worked out in this browser and only they are sent.
      </Alert>

      <Card title="1. The electronic records and their hash values">
        <div className="flex flex-wrap gap-2">
          <input ref={picker} type="file" multiple className="hidden" onChange={(e) => addFiles(e.target.files)} />
          <Button variant="secondary" onClick={() => picker.current?.click()}><Fingerprint className="h-4 w-4" />Choose files to hash</Button>
          <Button variant="ghost" onClick={() => setFiles((fs) => [...fs, { id: nextId++, name: "", size: null, modified: "", sha256: "", sha1: "", md5: "", other_alg: "", other_value: "", entered: true }])}>
            <FilePlus2 className="h-4 w-4" />Enter a hash by hand
          </Button>
        </div>
        <div className="mt-4 space-y-3">
          {files.map((f, i) => (
            <div key={f.id} className="rounded-lg border border-line p-3">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0 flex-1">
                  {f.entered && !f.size
                    ? <Input value={f.name} placeholder="File name" onChange={(e) => patch(f.id, { name: e.target.value })} />
                    : <p className="truncate text-sm font-medium text-ink">{i + 1}. {f.name}</p>}
                  {f.size != null && <p className="text-xs text-muted">{size(f.size)} · last modified {f.modified}</p>}
                </div>
                <Button variant="danger" onClick={() => setFiles((fs) => fs.filter((x) => x.id !== f.id))} title="Remove"><Trash2 className="h-4 w-4" /></Button>
              </div>
              {f.busy ? <p className="mt-2 text-xs text-muted">Working out the hash…</p> : f.entered ? (
                <div className="mt-2 grid gap-2">
                  {f.note && <p className="text-xs text-warn-ink">{f.note}</p>}
                  <div><Label>SHA-256</Label><Input value={f.sha256} onChange={(e) => patch(f.id, { sha256: e.target.value })} className="font-mono text-xs" /></div>
                  <div className="grid gap-2 sm:grid-cols-2">
                    <div><Label hint="optional">MD5</Label><Input value={f.md5} onChange={(e) => patch(f.id, { md5: e.target.value })} className="font-mono text-xs" /></div>
                    <div><Label hint="optional">SHA-1</Label><Input value={f.sha1} onChange={(e) => patch(f.id, { sha1: e.target.value })} className="font-mono text-xs" /></div>
                  </div>
                </div>
              ) : (
                <div className="mt-2 space-y-1 font-mono text-[11px] break-all text-ink-2">
                  <p>SHA-256: {f.sha256}</p><p>SHA-1: {f.sha1}</p>
                </div>
              )}
            </div>
          ))}
        </div>
        {files.some((f) => f.entered) && (
          <p className="mt-3 text-xs text-muted">
            To work out a hash on the computer: Windows: <code>certutil -hashfile &quot;file name&quot; SHA256</code>; Mac: <code>shasum -a 256 &quot;file name&quot;</code>; Linux: <code>sha256sum &quot;file name&quot;</code>.
          </p>
        )}
      </Card>

      <Card title="2. The device or source">
        <Label>The record was taken from (tick)</Label>
        <Ticks items={SOURCES} value={device.sources} set={(v) => setDevice({ ...device, sources: v })} />
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          {device.sources.includes("other") && <div className="sm:col-span-2"><Label>Other source</Label><Input value={device.other_source} onChange={(e) => setDevice({ ...device, other_source: e.target.value })} /></div>}
          <div><Label>Make & model</Label><Input value={device.make_model} onChange={(e) => setDevice({ ...device, make_model: e.target.value })} /></div>
          <div><Label>Colour</Label><Input value={device.color} onChange={(e) => setDevice({ ...device, color: e.target.value })} /></div>
          <div><Label>Serial number</Label><Input value={device.serial} onChange={(e) => setDevice({ ...device, serial: e.target.value })} /></div>
          <div><Label hint="as applicable">IMEI / UIN / UID / MAC / Cloud ID</Label><Input value={device.device_id} onChange={(e) => setDevice({ ...device, device_id: e.target.value })} /></div>
          <div className="sm:col-span-2">
            <Label hint="section 63(4)(a)">What the record is and how it was produced</Label>
            <Textarea value={device.other_info} onChange={(e) => setDevice({ ...device, other_info: e.target.value })}
              placeholder="e.g. WhatsApp chat between the complainant and the accused from 01/03/2026 to 15/03/2026, exported with the 'Export chat' option and copied to a pen drive" />
          </div>
        </div>
      </Card>

      <Card title="3. Part A: the party producing the record">
        <PersonFields p={party} set={(v) => setParty({ ...party, ...v })} />
        <div className="mt-4"><Label>The device or source is … by me (tick)</Label>
          <Ticks items={CONTROL} value={party.control} set={(v) => setParty({ ...party, control: v })} />
        </div>
      </Card>

      <Card title="4. Part B: the expert" actions={
        <label className="flex items-center gap-2 text-xs text-ink-2"><input type="checkbox" className="accent-[var(--brand)]" checked={partB} onChange={(e) => setPartB(e.target.checked)} />Include Part B</label>}>
        {partB ? <PersonFields p={expert} set={(v) => setExpert({ ...expert, ...v })} expert />
          : <p className="text-sm text-muted">Part B left out. The Schedule has both parts; leave it out only if the expert gives a separate certificate.</p>}
        {partB && <p className="mt-3 text-xs text-muted">Leave blank to print Part B with blanks for the expert to fill in by hand.</p>}
      </Card>

      <Card title="5. Court, place and date">
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="sm:col-span-2"><Label hint="optional">Court</Label><Input value={court.court} onChange={(e) => setCourt({ ...court, court: e.target.value })} placeholder="In the Court of the Chief Judicial Magistrate, Bhopal" /></div>
          <div><Label hint="optional">Case title</Label><Input value={court.case_title} onChange={(e) => setCourt({ ...court, case_title: e.target.value })} placeholder="State v. Ram Kumar" /></div>
          <div><Label hint="optional">Case number</Label><Input value={court.case_no} onChange={(e) => setCourt({ ...court, case_no: e.target.value })} /></div>
          <div><Label>Place</Label><Input value={place} onChange={(e) => setPlace(e.target.value)} /></div>
          <div><Label hint="DD/MM/YYYY; blank to fill in on signing">Date</Label><Input value={date} onChange={(e) => setDate(e.target.value)} /></div>
        </div>
        <p className="mt-3 text-xs text-muted">The time (IST, 24-hour) is left blank to be written in when the certificate is signed.</p>
      </Card>

      {error && <Alert tone="bad">{error}</Alert>}
      <div className="flex flex-wrap justify-end gap-2">
        <Button variant="secondary" onClick={() => download("docx")} loading={busy === "docx"} disabled={!files.length || hashing}><Download className="h-4 w-4" />Download Word</Button>
        <Button onClick={() => download("pdf")} loading={busy === "pdf"} disabled={!files.length || hashing}><FileDown className="h-4 w-4" />Download PDF</Button>
      </div>
    </div>
  );
}
