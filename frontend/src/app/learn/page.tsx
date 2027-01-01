"use client";

import { BookOpen, ChevronRight, FileSearch, FileSignature, Fingerprint, PenLine, Scale, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { Card, PageHeader } from "@/components/ui";
import { useAuth } from "@/lib/auth";

/** A law student's first page: the tools, in the order a student usually learns them, each with one thing to try. */
const STEPS = [
  { href: "/law", icon: BookOpen, title: "Read a Bare Act", try: "Open the Bharatiya Nyaya Sanhita and compare a section with its old IPC number." },
  { href: "/research", icon: FileSearch, title: "Research a question", try: "Ask: “When can anticipatory bail be refused?” and read the judgments it cites." },
  { href: "/precedent", icon: Scale, title: "Check a judgment", try: "Paste a citation from your notes and see whether it is still good law." },
  { href: "/drafting", icon: PenLine, title: "Draft on a practice case", try: "Pick a format, choose “Use a practice case” and draft a bail application." },
  { href: "/compliance", icon: ShieldCheck, title: "Check a petition like the registry", try: "Upload your draft and see the defects a court registry would raise." },
  { href: "/agreements", icon: FileSignature, title: "Draft an agreement", try: "Make a rent agreement or an NDA and read its legality check." },
  { href: "/evidence-certificate", icon: Fingerprint, title: "Electronic evidence", try: "Prepare a s.63 BSA certificate for a WhatsApp chat." },
];

export default function LearnPage() {
  const { user } = useAuth();
  const first = user?.name?.split(" ")[0];
  return (
    <>
      <PageHeader title={`Start here${first ? `, ${first}` : ""}`}
        subtitle="Learn research and drafting on the same tools advocates use, with real Bare Acts and judgments. Try one thing from each card." />
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {STEPS.map((s, i) => (
          <Link key={s.href} href={s.href} className="group flex flex-col gap-2 rounded-xl border-2 border-line bg-surface p-5 transition hover:border-brand/50 hover:shadow-sm">
            <span className="flex items-center gap-3">
              <span className="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-brand/10 text-brand dark:text-accent"><s.icon className="h-5 w-5" /></span>
              <span className="text-base font-semibold text-ink"><span className="mr-1 text-muted">{i + 1}.</span>{s.title}</span>
            </span>
            <span className="text-sm text-ink-2">Try: {s.try}</span>
            <span className="mt-auto inline-flex items-center gap-1 pt-1 text-sm font-medium text-brand dark:text-accent">Open <ChevronRight className="h-4 w-4 transition group-hover:translate-x-0.5" /></span>
          </Link>
        ))}
      </div>
      <div className="mt-6">
        <Card title="Good to know">
          <ul className="list-disc space-y-1 pl-5 text-sm text-ink-2">
            <li>Practice cases use made-up facts. Nothing you draft here is filed anywhere.</li>
            <li>AI answers can be wrong. Check every section and judgment against the source before you rely on it.</li>
            <li>Your drafts are saved under “My drafts” in the Drafting Assistant, so you can come back to them.</li>
          </ul>
        </Card>
      </div>
    </>
  );
}
