"use client";

import { useState } from "react";
import { Input, Select } from "@/components/ui";
import { CITIES, OTHER_INDUSTRIES, STATES, UTS, splitPlace } from "@/lib/india";

const OTHER = "__other__";

/** State/UT dropdown. */
export function StateSelect({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <Select value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">Choose a State or UT</option>
      <optgroup label="States">{STATES.map((s) => <option key={s} value={s}>{s}</option>)}</optgroup>
      <optgroup label="Union Territories">{UTS.map((s) => <option key={s} value={s}>{s}</option>)}</optgroup>
    </Select>
  );
}

/** Place of signing: State dropdown, then a city dropdown for that State (or type another city). Gives "City, State". */
export function PlacePicker({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  const init = splitPlace(value);
  const [state, setState] = useState(init.state);
  const [city, setCity] = useState(init.city);
  const [typing, setTyping] = useState(!!init.city && !!init.state && !CITIES[init.state]?.includes(init.city));
  const emit = (s: string, c: string) => onChange(s ? (c ? `${c}, ${s}` : s) : c);
  return (
    <div className="grid gap-2 sm:grid-cols-2">
      <StateSelect value={state} onChange={(s) => { setState(s); setCity(""); setTyping(false); emit(s, ""); }} />
      {typing ? (
        <div className="flex gap-1.5">
          <Input value={city} onChange={(e) => { setCity(e.target.value); emit(state, e.target.value); }} placeholder="City or town" autoFocus />
          <button type="button" className="shrink-0 text-xs text-brand hover:underline dark:text-accent" onClick={() => { setTyping(false); setCity(""); emit(state, ""); }}>List</button>
        </div>
      ) : (
        <Select value={city} disabled={!state} onChange={(e) => {
          if (e.target.value === OTHER) { setTyping(true); setCity(""); emit(state, ""); return; }
          setCity(e.target.value); emit(state, e.target.value);
        }}>
          <option value="">{state ? "Choose the city" : "Choose the State first"}</option>
          {(CITIES[state] ?? []).map((c) => <option key={c} value={c}>{c}</option>)}
          {state && <option value={OTHER}>Other city or town…</option>}
        </Select>
      )}
    </div>
  );
}

/** Industry dropdown: sectors with their own checks first, then other industries, or type one. */
export function IndustrySelect({ value, onChange, packs }: { value: string; onChange: (v: string) => void; packs: { key: string; label: string }[] }) {
  const listed = (v: string) => packs.some((p) => p.label === v) || OTHER_INDUSTRIES.includes(v);
  const [typing, setTyping] = useState(!!value && !listed(value));
  if (typing) return (
    <div className="flex gap-1.5">
      <Input value={value} onChange={(e) => onChange(e.target.value)} placeholder="Type the industry" autoFocus />
      <button type="button" className="shrink-0 text-xs text-brand hover:underline dark:text-accent" onClick={() => { setTyping(false); onChange(""); }}>List</button>
    </div>
  );
  return (
    <Select value={listed(value) ? value : ""} onChange={(e) => {
      if (e.target.value === OTHER) { setTyping(true); onChange(""); return; }
      onChange(e.target.value);
    }}>
      <option value="">Choose the industry (optional)</option>
      {packs.length > 0 && <optgroup label="With sector clauses and checks">{packs.map((p) => <option key={p.key} value={p.label}>{p.label}</option>)}</optgroup>}
      <optgroup label="Other industries">{OTHER_INDUSTRIES.map((i) => <option key={i} value={i}>{i}</option>)}</optgroup>
      <option value={OTHER}>Other, type it…</option>
    </Select>
  );
}
