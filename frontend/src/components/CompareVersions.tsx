"use client";

import { GitCompare } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Card, Label, Select, Textarea } from "@/components/ui";
import { api, upload, type Doc } from "@/lib/api";

type Op = { t: "same" | "del" | "add"; s: string };
const MAX_UNITS = 2500;   // sentences on each side
const MAX_WORDS = 1500;   // words in one changed run compared word by word

/** Longest common subsequence diff of two token lists. */
function lcs(a: string[], b: string[], key: (x: string) => string = (x) => x): Op[] {
  const n = a.length, m = b.length, w = m + 1;
  const ka = a.map(key), kb = b.map(key);
  const dp = new Uint32Array((n + 1) * w);
  for (let i = n - 1; i >= 0; i--)
    for (let j = m - 1; j >= 0; j--)
      dp[i * w + j] = ka[i] === kb[j] ? dp[(i + 1) * w + j + 1] + 1 : Math.max(dp[(i + 1) * w + j], dp[i * w + j + 1]);
  const out: Op[] = [];
  let i = 0, j = 0;
  while (i < n && j < m) {
    if (ka[i] === kb[j]) { out.push({ t: "same", s: b[j] }); i++; j++; }
    else if (dp[(i + 1) * w + j] >= dp[i * w + j + 1]) out.push({ t: "del", s: a[i++] });
    else out.push({ t: "add", s: b[j++] });
  }
  while (i < n) out.push({ t: "del", s: a[i++] });
  while (j < m) out.push({ t: "add", s: b[j++] });
  return out;
}

const norm = (s: string) => s.replace(/\s+/g, " ").trim().toLowerCase();
/** Sentences and clause headings: the unit two versions of an agreement are matched on. */
function units(text: string): string[] {
  return text.replace(/\r/g, "").split(/\n\s*\n|(?<=[a-z)]{2}[.;:])\s+(?=[A-Z0-9("])|\n(?=\s*(?:\d+(?:\.\d+)*[.)]|\([a-z0-9]+\))\s)/)
    .map((s) => s.replace(/\s+/g, " ").trim()).filter(Boolean);
}

interface Piece { kind: "same" | "change"; ops: Op[] }

function compare(a: string, b: string): Piece[] | null {
  const ua = units(a), ub = units(b);
  if (ua.length > MAX_UNITS || ub.length > MAX_UNITS) return null;
  const pieces: Piece[] = [];
  let del: string[] = [], add: string[] = [];
  const flush = () => {
    if (!del.length && !add.length) return;
    const wa = del.join(" ").split(/(\s+)/), wb = add.join(" ").split(/(\s+)/);
    const ops = wa.length + wb.length <= MAX_WORDS * 2
      ? lcs(wa, wb, (x) => (/^\s+$/.test(x) ? " " : x))
      : [...(del.length ? [{ t: "del" as const, s: del.join(" ") }] : []), ...(add.length ? [{ t: "add" as const, s: add.join(" ") }] : [])];
    pieces.push({ kind: "change", ops });
    del = []; add = [];
  };
  for (const op of lcs(ua, ub, norm)) {
    if (op.t === "same") { flush(); pieces.push({ kind: "same", ops: [op] }); }
    else if (op.t === "del") del.push(op.s);
    else add.push(op.s);
  }
  flush();
  return pieces;
}

/** Compare two versions of an agreement: what the other side deleted, added or changed. */
export function CompareVersions({ current }: { current?: string }) {
  const [a, setA] = useState(current ?? "");
  const [b, setB] = useState("");
  const [docs, setDocs] = useState<Doc[]>([]);
  const [busy, setBusy] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [res, setRes] = useState<Piece[] | null | undefined>(undefined);
  const [onlyChanges, setOnlyChanges] = useState(true);

  useEffect(() => { api<Doc[]>("/api/documents").then((d) => setDocs(d.filter((x) => x.status === "done"))).catch(() => {}); }, []);

  async function fromDoc(id: string, set: (t: string) => void) {
    if (!id) return;
    setErr(null); setBusy("Reading the document…");
    try { set((await api<{ text: string }>(`/api/documents/${id}/text`)).text); }
    catch (e) { setErr((e as Error).message); }
    setBusy(null);
  }
  async function fromFile(f: File, set: (t: string) => void) {
    setErr(null); setBusy(`Reading ${f.name}…`);
    try {
      const fd = new FormData(); fd.append("file", f); fd.append("use_ai", "false");
      const d = await upload<Doc>("/api/documents", fd);
      for (let i = 0; i < 120; i++) {
        const x = await api<Doc>(`/api/documents/${d.id}`);
        if (x.status === "done") { set((await api<{ text: string }>(`/api/documents/${d.id}/text`)).text); setBusy(null); return; }
        if (x.status === "failed") throw new Error(`Could not read ${f.name}. Use a text PDF or Word file, or paste the text.`);
        await new Promise((r) => setTimeout(r, 2000));
      }
      throw new Error("Reading the file is taking long. Pick it from the list when it is ready.");
    } catch (e) { setErr((e as Error).message); }
    setBusy(null);
  }

  const stats = useMemo(() => {
    if (!res) return null;
    let del = 0, add = 0;
    for (const p of res) for (const o of p.ops) if (o.t !== "same" && o.s.trim()) { if (o.t === "del") del++; else add++; }
    return { changes: res.filter((p) => p.kind === "change").length, del, add };
  }, [res]);

  const side = (label: string, val: string, set: (t: string) => void, mine: boolean) => (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between gap-2">
        <Label>{label}</Label>
        {mine && current && <button type="button" className="text-xs text-brand hover:underline dark:text-accent" onClick={() => set(current)}>Use the draft above</button>}
      </div>
      <Textarea rows={7} value={val} onChange={(e) => { set(e.target.value); setRes(undefined); }} placeholder="Paste the text, or pick a file below" />
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <Select className="max-w-[14rem]" value="" onChange={(e) => fromDoc(e.target.value, (t) => { set(t); setRes(undefined); })}>
          <option value="">Uploaded document…</option>
          {docs.map((d) => <option key={d.id} value={d.id}>{d.filename}</option>)}
        </Select>
        <label className="cursor-pointer text-brand hover:underline dark:text-accent">
          Upload Word / PDF
          <input type="file" accept=".pdf,.docx,.txt" className="hidden" onChange={(e) => { const f = e.target.files?.[0]; if (f) fromFile(f, (t) => { set(t); setRes(undefined); }); e.target.value = ""; }} />
        </label>
      </div>
    </div>
  );

  return (
    <Card title={<span className="flex items-center gap-2"><GitCompare className="h-4 w-4 text-muted" />Compare two versions</span>}>
      <div className="space-y-3 text-sm">
        <p className="text-xs text-ink-2">See exactly what the other side changed: put your version on the left and theirs on the right. Deleted words show struck through in red, added words in green. Spacing and line breaks are ignored.</p>
        <div className="grid gap-3 md:grid-cols-2">
          {side("Your version", a, setA, true)}
          {side("Their version", b, setB, false)}
        </div>
        {busy && <p className="text-xs text-muted">{busy}</p>}
        {err && <Alert tone="bad">{err}</Alert>}
        <Button variant="secondary" onClick={() => setRes(compare(a, b))} disabled={!a.trim() || !b.trim() || !!busy}><GitCompare className="h-4 w-4" />Compare</Button>
        {res === null && <Alert tone="warn">These texts are too long to compare here (over {MAX_UNITS} sentences each). Compare one part at a time.</Alert>}
        {res && stats && (
          <div className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="text-ink-2">{stats.changes === 0 ? "No differences in the words." : `${stats.changes} place${stats.changes === 1 ? "" : "s"} changed`}</span>
              <label className="flex items-center gap-1.5 text-ink-2"><input type="checkbox" checked={onlyChanges} onChange={(e) => setOnlyChanges(e.target.checked)} />Show only the changes</label>
            </div>
            <div className="max-h-[32rem] space-y-2 overflow-y-auto rounded-lg border border-line p-3 font-serif text-[13px] leading-relaxed text-ink">
              {res.map((p, i) => {
                if (p.kind === "same") return onlyChanges ? null : <p key={i} className="text-ink-2">{p.ops[0].s}</p>;
                const before = onlyChanges && i > 0 && res[i - 1].kind === "same" ? res[i - 1].ops[0].s : "";
                return (
                  <div key={i}>
                  {before && <p className="truncate text-xs text-muted">… {before.slice(-120)}</p>}
                  <p className="rounded border-l-2 border-warn bg-warn/5 px-2 py-1">
                    {p.ops.map((o, k) => o.t === "same" ? <span key={k}>{o.s}</span>
                      : o.t === "del" ? <del key={k} className="bg-bad/10 text-bad-ink">{o.s}</del>
                      : <ins key={k} className="bg-good/10 text-good-ink no-underline">{o.s}</ins>)}
                  </p>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}
