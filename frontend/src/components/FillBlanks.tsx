"use client";

import { ListChecks } from "lucide-react";
import { useState } from "react";
import { Button, Card, Input } from "@/components/ui";

// [TO BE FILLED: name of accused] / [TO BE FILLED] / [भरें: नाम] - the blanks every standard format leaves
const BLANK = /\[(?:TO BE FILLED|भरें)(?::\s*([^\]]*))?\]/g;
const MAX_HINT = 80;  // longer guidance is a whole section to write in the editor, not a box to fill
const MAX_FIELDS = 40;

interface Blank { n: number; label: string; line: string }

/** The short blanks of a draft as a form: what is typed replaces each blank in its place. */
export function blanksOf(text: string): Blank[] {
  const out: Blank[] = [];
  let n = 0;
  for (const m of text.matchAll(BLANK)) {
    const hint = (m[1] || "").trim();
    const at = m.index ?? 0;
    const start = text.lastIndexOf("\n", at) + 1;
    const line = text.slice(start, (text.indexOf("\n", at) + 1 || text.length + 1) - 1).trim();
    if (hint.length <= MAX_HINT) {
      // a bare blank is named by the words just before it ("FIR No. [TO BE FILLED] dated [TO BE FILLED]" -> "FIR No.", "dated")
      const before = text.slice(start, at).replace(BLANK, "…").split(/[,;:(…]/).pop()?.trim() ?? "";
      out.push({ n, label: hint || before.split(" ").slice(-5).join(" ") || "Blank", line });
    }
    n += 1;
    if (out.length >= MAX_FIELDS) break;
  }
  return out;
}

export function FillBlanks({ draft, onChange }: { draft: string; onChange: (text: string) => void }) {
  const [values, setValues] = useState<Record<number, string>>({});
  const blanks = blanksOf(draft);
  if (!blanks.length) return null;
  const filled = Object.values(values).filter((v) => v.trim()).length;

  function apply() {
    let n = -1;
    onChange(draft.replace(BLANK, (all) => {
      n += 1;
      const v = (values[n] ?? "").trim();
      return v ? v : all;
    }));
    setValues({});
  }

  return (
    <Card title={<span className="flex items-center gap-2"><ListChecks className="h-4 w-4 text-muted" />Fill the blanks ({blanks.length})</span>}
      actions={<Button onClick={apply} disabled={!filled}>Put into the draft</Button>}>
      <p className="mb-3 text-xs text-muted">Each box is a blank in the draft, in order. Fill what you know and press “Put into the draft”; what you leave empty stays as a blank. Long sections are written in the editor.</p>
      <div className="grid gap-2.5 sm:grid-cols-2">
        {blanks.map((b) => (
          <label key={b.n} className="block min-w-0">
            <span className="block truncate text-xs font-medium text-ink" title={b.line}>{b.label}</span>
            <Input value={values[b.n] ?? ""} onChange={(e) => setValues((v) => ({ ...v, [b.n]: e.target.value }))} placeholder={b.line.slice(0, 70)} />
          </label>
        ))}
      </div>
    </Card>
  );
}
