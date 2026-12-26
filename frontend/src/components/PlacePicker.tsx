"use client";

import { useState } from "react";
import { Input, Label, Select } from "@/components/ui";
import { DISTRICT_STATES, DISTRICTS_BY_STATE } from "@/lib/districts";

const OTHER = "__other__";
const codeOf = (name: string) => DISTRICT_STATES.find((s) => s.name === name)?.code;

/** State / UT, then a district of that State (or a place typed in). Both are saved as plain names. */
export function PlacePicker({ state, city, onChange, cityLabel = "City / district", hint }: {
  state: string; city: string; onChange: (v: { state: string; city: string }) => void; cityLabel?: string; hint?: string;
}) {
  const code = codeOf(state);
  const districts = code ? DISTRICTS_BY_STATE[code].districts : [];
  const [typing, setTyping] = useState(false);
  const typed = typing || !code || (!!city && !districts.includes(city));
  // A State saved earlier as free text ("UP") stays visible until it is changed.
  const oldState = state && !code ? state : "";
  return (
    <>
      <div><Label hint={hint}>State / UT</Label>
        <Select aria-label="State / UT" value={state} onChange={(e) => {
          const next = e.target.value; const nc = codeOf(next);
          setTyping(false);
          onChange({ state: next, city: nc && DISTRICTS_BY_STATE[nc].districts.includes(city) ? city : nc ? "" : city });
        }}>
          <option value="">Select…</option>
          {oldState && <option value={oldState}>{oldState}</option>}
          {DISTRICT_STATES.map((s) => <option key={s.code} value={s.name}>{s.name}</option>)}
        </Select></div>
      <div><Label hint={hint}>{cityLabel}</Label>
        {code && (
          <Select aria-label={cityLabel} value={typed ? OTHER : city} onChange={(e) => {
            const v = e.target.value;
            if (v === OTHER) { setTyping(true); onChange({ state, city: "" }); } else { setTyping(false); onChange({ state, city: v }); }
          }}>
            <option value="">Select…</option>
            {districts.map((d) => <option key={d} value={d}>{d}</option>)}
            <option value={OTHER}>Other (type it)</option>
          </Select>
        )}
        {typed && <Input className={code ? "mt-2" : ""} aria-label={`${cityLabel} (typed)`} value={city} maxLength={80}
          placeholder={code ? "Town / place" : "Pick the State, or type the city"} onChange={(e) => onChange({ state, city: e.target.value })} />}
      </div>
    </>
  );
}

/** Every district name, for a search box that suggests places. */
export const ALL_DISTRICTS = Array.from(new Set(Object.values(DISTRICTS_BY_STATE).flatMap((s) => s.districts))).sort((a, b) => a.localeCompare(b));
