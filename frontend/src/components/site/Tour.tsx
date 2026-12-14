"use client";

import clsx from "clsx";
import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useState, type ReactNode } from "react";
import { TickList } from "./Visuals";

export interface TourItem { key: string; label: string; title: string; points: string[]; href: string; visual: ReactNode }

/** One product view at a time, chosen from tabs: replaces a long run of alternating sections. */
export function Tour({ items }: { items: TourItem[] }) {
  const [active, setActive] = useState(items[0].key);
  const cur = items.find((i) => i.key === active) ?? items[0];
  return (
    <div>
      <div role="tablist" aria-label="Product tour" className="-mx-4 flex gap-1 overflow-x-auto px-4 pb-1 sm:mx-0 sm:flex-wrap sm:justify-center sm:px-0">
        {items.map((i) => (
          <button key={i.key} role="tab" aria-selected={i.key === active} aria-controls={`tour-${i.key}`} onClick={() => setActive(i.key)}
            className={clsx("shrink-0 rounded-full border px-4 py-2 text-sm font-medium transition",
              i.key === active ? "border-brand bg-brand text-brand-ink shadow-sm" : "border-line bg-surface text-ink-2 hover:border-brand/40 hover:text-ink")}>
            {i.label}
          </button>
        ))}
      </div>
      <div id={`tour-${cur.key}`} role="tabpanel" key={cur.key} className="site-rise mt-10 grid items-center gap-10 lg:grid-cols-[1fr_1.1fr]">
        <div>
          <h3 className="font-display text-2xl font-semibold tracking-tight text-ink sm:text-3xl">{cur.title}</h3>
          <div className="mt-5"><TickList items={cur.points} /></div>
          <Link href={cur.href} className="mt-6 inline-flex items-center gap-1.5 text-sm font-semibold text-brand hover:gap-2.5 dark:text-accent">Learn more<ArrowRight className="h-4 w-4" /></Link>
        </div>
        <div className="relative">
          <div className="absolute -inset-4 rounded-[28px] bg-gradient-to-br from-brand/10 via-transparent to-accent/15" aria-hidden />
          <div className="relative">{cur.visual}</div>
        </div>
      </div>
    </div>
  );
}
