import {
  ArrowRight, BadgeCheck, Banknote, BookOpen, Building2, CalendarClock, FileSearch, FileSignature, Fingerprint, Gavel, GitCompareArrows, GraduationCap,
  Handshake, HeartHandshake, Landmark,
  Languages, Lock, Scale, ShieldCheck, Sparkles, UserRound, Users,
} from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { CtaBand, Eyebrow, Faq, IconCard, NavyBand, Section, Site } from "@/components/site/Site";
import { SOCIAL } from "@/components/site/Social";
import { Tour, type TourItem } from "@/components/site/Tour";
import { QrCode } from "@/components/QrCode";
import { lakh, siteStats, type SiteStats } from "@/lib/siteStats";
import {
  DeskShot, DirectoryShot, ExplainShot, HearingShot, PrecedentShot, RegistryShot, ResearchShot, ScalesArt, TickList,
} from "@/components/site/Visuals";

export const metadata: Metadata = {
  title: { absolute: "Nyay Apex · Legal practice suite for every court" },
  description: "Research Supreme Court, High Court and tribunal judgments, check how each holding was treated later, run matters in any court, "
    + "find a verified advocate, and understand legal papers in simple English or Hindi. Every AI answer is sourced and under your control.",
};

const courts = (s: SiteStats) => [
  { icon: Landmark, title: "Supreme Court", text: "Judgments since 1950, SLP paper-books, cause lists" },
  { icon: Building2, title: "High Courts", text: `Judgments of ${s.high_courts} High Courts, more being added; drafts for every High Court` },
  { icon: Scale, title: "Tribunals", text: "NCLT and NCLAT orders; drafts for NCLT, DRT, NGT, ITAT, CAT and more" },
  { icon: Gavel, title: "District courts", text: "Drafts in court form, limitation, court fees, hearings" },
];

const facts = (s: SiteStats) => [
  [lakh(s.judgments), `judgments & orders: Supreme Court, ${s.high_courts} High Courts, NCLT and NCLAT`],
  [s.acts.toLocaleString("en-IN"), `Central Acts and the Constitution, ${s.sections.toLocaleString("en-IN")} sections; BNS, BNSS and BSA mapped to the old codes`],
  [s.formats.toLocaleString("en-IN"), "drafting formats: district courts to the Supreme Court, tribunals, agreements and MoUs"],
  ["0", "case-outcome predictions, ever"],
];

const TOUR: TourItem[] = [
  { key: "research", label: "Legal research", title: "Every answer shows the judgment and page it rests on", visual: <ResearchShot />, href: "/features#research",
    points: ["Search by issue, case name, citation or section: BNS 103 also finds the case law on IPC 302.",
      "Supreme Court, High Court and tribunal judgments, each labelled with its court and its weight.",
      "Ask in Hindi or Hinglish; legal terms are matched to the judgments' English words."] },
  { key: "precedent", label: "Precedent check", title: "Still good law? Checked holding by holding", visual: <PrecedentShot />, href: "/features#precedent",
    points: ["Each legal proposition of a judgment, with how later judgments followed, distinguished, doubted or overruled it.",
      "Overruling counted only where a higher court or a larger bench could overrule, by rule, not by AI.",
      "Every reading shows the later judgment's own words, page and paragraph."] },
  { key: "hearings", label: "Hearings", title: "Know the day before when your matter is listed", visual: <HearingShot />, href: "/features#hearings",
    points: ["Supreme Court matters found in the daily and advance cause lists by case or diary number.",
      "Hearing notes, follow-up tasks and the next date in one timeline, for matters in any court.",
      "A reminder before every date, and a calendar feed for your phone."] },
  { key: "drafting", label: "Drafting & filing", title: "Paper-books that are ready for the registry counter", visual: <RegistryShot />, href: "/features#filing",
    points: ["SLP paper-book in Supreme Court format: index, synopsis, petition, affidavit, annexures.",
      "Margins, fonts, page numbering, annexure marking and limitation checked before filing.",
      "A draft stays a draft until an advocate approves it."] },
  { key: "directory", label: "Find an advocate", title: "Consult a verified advocate, in any court", visual: <DirectoryShot />, href: "/advocates",
    points: ["Every listed advocate's Bar enrolment is checked; profiles carry factual particulars only.",
      "Request a consultation; the advocate confirms the fee and time, and you pay the advocate directly.",
      "Share papers only with that advocate, and hand over the case in one step if you engage them."] },
  { key: "individuals", label: "For individuals", title: "Your own case, explained in words you understand", visual: <ExplainShot />, href: "/individuals",
    points: ["Upload an FIR, notice, summons or order and read it in simple English or Hindi.",
      "Keep court dates, papers and questions for your advocate together.",
      "Information, not advice: always a pointer to an advocate or free legal aid."] },
];

const AUDIENCE = [
  { icon: UserRound, title: "Advocates", text: "Matters, research and drafts in one place, in any court.", href: "/features#research" },
  { icon: Building2, title: "Chambers & firms", text: "Seniors, juniors and clerks on the same matters, with roles and an activity trail.", href: "/features#chamber" },
  { icon: Landmark, title: "Corporate legal", text: "Litigation tracked with counsel, documents and deadlines.", href: "/features#team" },
  { icon: GraduationCap, title: "Law students", text: "Research and training drafts, marked as training, never as filing-ready.", href: "/features#team" },
  { icon: HeartHandshake, title: "Individuals", text: "Follow your own case, understand it in Hindi, and find an advocate.", href: "/individuals" },
];

const SERVICES = [
  { icon: FileSearch, title: "Legal research", href: "/features#research", text: "Supreme Court, High Court and tribunal judgments, searchable by issue, citation, section or bench." },
  { icon: Scale, title: "Precedent check", href: "/features#precedent", text: "How later judgments treated each holding, with bench strength and a citation graph." },
  { icon: BookOpen, title: "Bare acts", href: "/features#bare-acts", text: "The Constitution and 200 Central Acts word for word; BNS, BNSS and BSA with the old section each replaced." },
  { icon: FileSignature, title: "Drafting & filing", href: "/features#filing", text: "Formats in court form for district courts, every High Court, tribunals and the Supreme Court." },
  { icon: ShieldCheck, title: "Registry compliance", href: "/features#compliance", text: "Format, annexures, limitation and court fees checked before the counter." },
  { icon: CalendarClock, title: "Hearings & cause lists", href: "/features#hearings", text: "Listings, notes, tasks and reminders for every matter." },
  { icon: BadgeCheck, title: "Advocate directory", href: "/advocates", text: "Verified advocates for every court; consultations, papers and handover." },
  { icon: Users, title: "Chamber & clients", href: "/features#chamber", text: "Team roles, tasks and a client portal that shows only what you share." },
  { icon: Handshake, title: "Agreements & MoUs", href: "/features#agreements", text: "Employment, NDA, distribution, lease, MoU and more under Indian law; any agreement reviewed clause by clause." },
  { icon: Fingerprint, title: "s. 63 BSA certificate", href: "/features#evidence-tools", text: "The electronic-evidence certificate in the Schedule's form, with file hashes worked out on your own computer." },
  { icon: GitCompareArrows, title: "Contradictions finder", href: "/features#evidence-tools", text: "A witness's statements compared: contradictions and omissions, each with its page, and questions for cross." },
  { icon: Banknote, title: "Cheque bounce kit", href: "/features#evidence-tools", text: "Every s. 138 NI Act date and what is still open, with the notice and complaint drafted from your facts." },
];

const sources = (s: SiteStats) => [
  ["Supreme Court of India", "Reported judgments (e-SCR), 1950 onwards"],
  [`${s.high_courts} High Courts`, "Judgments from the eCourts open dataset (CC-BY-4.0); more courts being added"],
  ["NCLT and NCLAT", "Orders from IBBI's public list and the NCLAT website, with the source link kept"],
  ["India Code & Gazette of India", "The Constitution, BNS, BNSS, BSA and 200 Central Acts"],
];

const STEPS = [
  ["Create your account", "Sign up with WhatsApp or email in a minute and pick how you will use Nyay Apex."],
  ["Add your matters and papers", "Upload records, orders or an FIR. Text, dates and citations are read on our server."],
  ["Research, prepare, follow", "Ask questions with sources, prepare filings, and get reminded before every date."],
];

const PRINCIPLES = [
  "Every AI answer is labelled and shows the sources it was given.",
  "No prediction of case outcomes and no profiling of judges.",
  "Nothing is filed automatically; an advocate approves every draft.",
  "Phone numbers, emails, Aadhaar and PAN are masked before text reaches the AI provider.",
];

const faq = (s: SiteStats): [string, React.ReactNode][] => [
  ["Which courts does Nyay Apex cover?", `Matters, hearings, drafts and the advocate directory work for every court: district courts, High Courts, tribunals and the Supreme Court. The research library holds ${lakh(s.judgments)} judgments and orders of the Supreme Court, ${s.high_courts} High Courts, NCLT and NCLAT; the other High Courts are being added.`],
  ["Does the AI tell me whether I will win my case?", "No. Nyay Apex never predicts outcomes, scores a case's chances or profiles judges. It finds and explains the law and the record; decisions stay with the advocate."],
  ["Where do the judgments and bare acts come from?", <>Supreme Court judgments from the Court&apos;s e-SCR reports; High Court judgments from the eCourts open dataset; NCLT and NCLAT orders from IBBI&apos;s public list and the NCLAT website; Acts from India Code and the Gazette of India. Judgments a court has asked to withhold are left out. See <Link href="/about" className="text-brand underline dark:text-accent">About</Link>.</>],
  ["How are advocates in the directory checked?", "An advocate can publish a profile only after their Bar enrolment is verified. Profiles show factual particulars only, as Bar Council rules require: no ratings, reviews or paid ranking. Fees go to the advocate directly."],
  ["Can I use it in Hindi?", "Yes. You can ask questions in Hindi or Hinglish, and individuals can read explanations of their papers in Hindi."],
  ["Who can see my matters and documents?", "Only your account (and, in a chamber, the people on the matter). Clients see only what you share. Your documents are never used to train AI models."],
  ["Is Nyay Apex connected to any court?", "No. It is an independent service and is not affiliated with or endorsed by the Supreme Court, any High Court or any tribunal."],
];

/** Search engines: the organisation, its logo and its official social pages. */
const ORG_LD = {
  "@context": "https://schema.org", "@type": "Organization", name: "Nyay Apex", url: "https://nyayapex.ai",
  logo: "https://nyayapex.ai/logo.png", sameAs: SOCIAL.map((s) => s.href),
};

export default async function Home() {
  const s = await siteStats();
  const [COURTS, FACTS, SOURCES, FAQ] = [courts(s), facts(s), sources(s), faq(s)];
  return (
    <Site>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(ORG_LD) }} />
      {/* Hero */}
      <NavyBand>
        <ScalesArt className="pointer-events-none absolute -right-10 top-10 hidden h-[420px] w-[420px] opacity-[0.10] lg:block" />
        <div className="mx-auto grid max-w-6xl gap-12 px-4 pb-24 pt-16 sm:px-6 sm:pt-20 lg:grid-cols-[1.05fr_1fr] lg:items-center">
          <div className="site-rise">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/5 px-3 py-1 text-xs text-[#cfd8ec]">
              <Sparkles className="h-3.5 w-3.5 text-[#d4af37]" />Legal practice suite for every court in India
            </div>
            <h1 className="mt-6 font-display text-[40px] font-semibold leading-[1.06] tracking-tight text-white sm:text-[56px]">
              Your digital <span className="whitespace-nowrap bg-gradient-to-r from-[#f0d77b] to-[#d4af37] bg-clip-text text-transparent">co‑counsel</span>, from district court to Supreme Court.
            </h1>
            <p className="mt-6 max-w-xl text-lg leading-relaxed text-[#cfd8ec]/90">
              Research judgments with their sources, check how every holding was treated later, run your matters and hearings,
              and meet clients through a verified advocate directory.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link href="/login?view=register" className="inline-flex items-center gap-2 rounded-xl bg-[#d4af37] px-6 py-3.5 text-sm font-semibold text-[#0b2d6b] shadow-lg shadow-black/25 hover:brightness-105">
                Create account<ArrowRight className="h-4 w-4" /></Link>
              <Link href="/advocates" className="inline-flex items-center gap-2 rounded-xl border border-white/25 px-6 py-3.5 text-sm font-medium text-white hover:bg-white/10">Find an advocate</Link>
            </div>
            <div className="mt-6 hidden w-fit items-center gap-3 rounded-2xl border border-white/15 bg-white/5 p-2.5 pr-4 md:flex">
              <QrCode value="https://nyayapex.ai/login?view=register" size={76} download={false} />
              <p className="max-w-[13rem] text-xs leading-snug text-[#cfd8ec]"><b className="block text-sm text-white">Sign up on your phone</b>
                Scan with the phone camera to open Create account there.</p>
            </div>
            <div className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-sm text-[#cfd8ec]/80">
              <span className="inline-flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-[#d4af37]" />Sources on every answer</span>
              <span className="inline-flex items-center gap-2"><Lock className="h-4 w-4 text-[#d4af37]" />Your papers stay private</span>
              <span className="inline-flex items-center gap-2"><Languages className="h-4 w-4 text-[#d4af37]" />English &amp; हिन्दी</span>
            </div>
          </div>
          <div className="site-rise-2 relative">
            <DeskShot />
            <div className="absolute -bottom-8 -left-6 hidden w-60 rounded-2xl border border-line bg-surface p-4 shadow-xl sm:block">
              <div className="flex items-center gap-2 text-xs font-semibold text-ink"><Languages className="h-4 w-4 text-accent-ink" />अग्रिम ज़मानत</div>
              <p className="mt-1 text-[11px] leading-snug text-ink-2">Hindi questions find the same judgments as English ones.</p>
            </div>
          </div>
        </div>

        {/* Courts covered */}
        <div className="border-t border-white/10 bg-white/[0.03]">
          <ul className="mx-auto grid max-w-6xl grid-cols-2 gap-px px-4 sm:px-6 lg:grid-cols-4">
            {COURTS.map((c) => (
              <li key={c.title} className="flex items-center gap-3 py-5 pr-4">
                <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl border border-white/15 bg-white/5 text-[#e2c25e]"><c.icon className="h-5 w-5" /></span>
                <div className="min-w-0">
                  <div className="text-sm font-semibold text-white">{c.title}</div>
                  <div className="text-xs leading-snug text-[#cfd8ec]/75">{c.text}</div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </NavyBand>

      {/* Facts */}
      <div className="mx-auto max-w-6xl px-4 pt-14 sm:px-6">
        <ul className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-line bg-line lg:grid-cols-4">
          {FACTS.map(([big, small]) => (
            <li key={small} className="bg-surface px-6 py-6">
              <div className="font-display text-3xl font-semibold text-brand dark:text-ink">{big}</div>
              <div className="mt-1 text-sm leading-snug text-ink-2">{small}</div>
            </li>
          ))}
        </ul>

        {/* Live from the library: a court appears here as soon as its judgments are imported */}
        {s.forums.length > 0 && (
          <div className="mt-6 rounded-2xl border border-line bg-surface p-5">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-sm font-semibold text-ink">In the library now</h2>
              <span className="text-xs text-muted">Updated every half hour; more High Courts are being added</span>
            </div>
            <ul className="mt-3 flex flex-wrap gap-2">
              {s.forums.map((f) => (
                <li key={f.code} className="inline-flex items-center gap-2 rounded-full border border-line bg-bg px-3 py-1.5 text-xs text-ink-2">
                  <span className="font-medium text-ink">{f.short}</span>
                  <span className="tabular-nums text-brand dark:text-accent">{lakh(f.count)}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* What's new: the list comes from the server (services/site_content.py), so a new feature shows without a website build */}
      {!!s.whats_new?.length && (
        <Section eyebrow="What's new" title="Recently added to Nyay Apex">
          <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {s.whats_new.map((w) => (
              <li key={w.title}>
                <Link href={w.href} className="group flex h-full flex-col rounded-2xl border border-line bg-surface p-5 transition hover:-translate-y-0.5 hover:border-brand/30">
                  <time dateTime={w.date} className="text-xs font-medium uppercase tracking-wide text-accent-ink">
                    {new Date(`${w.date}T00:00:00Z`).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" })}
                  </time>
                  <h3 className="mt-1.5 text-[17px] font-semibold text-ink">{w.title}</h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-ink-2">{w.text}</p>
                  <span className="mt-auto inline-flex items-center gap-1 pt-4 text-sm font-medium text-brand opacity-80 group-hover:gap-2 group-hover:opacity-100 dark:text-accent">See it<ArrowRight className="h-4 w-4" /></span>
                </Link>
              </li>
            ))}
          </ul>
        </Section>
      )}

      {/* Product tour */}
      <Section eyebrow="The platform" title="One workspace for research, matters and clients" intro="Pick a part of Nyay Apex to see how it works." center>
        <Tour items={TOUR} />
      </Section>

      {/* Who it is for */}
      <Section tint eyebrow="Who it is for" title="Built for everyone who works with the law" center>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {AUDIENCE.map((a) => (
            <Link key={a.title} href={a.href} className="group flex flex-col rounded-2xl border border-line bg-bg p-5 transition hover:-translate-y-0.5 hover:border-brand/30 hover:shadow-lg">
              <span className="grid h-11 w-11 place-items-center rounded-xl bg-accent-soft text-accent-ink transition group-hover:bg-brand group-hover:text-[#e2c25e]"><a.icon className="h-5 w-5" /></span>
              <h3 className="mt-4 font-semibold text-ink">{a.title}</h3>
              <p className="mt-1.5 flex-1 text-sm leading-relaxed text-ink-2">{a.text}</p>
              <span className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-brand opacity-70 group-hover:opacity-100 dark:text-accent">Learn more<ArrowRight className="h-3.5 w-3.5" /></span>
            </Link>
          ))}
        </div>
      </Section>

      {/* All services */}
      <Section eyebrow="Services" title="Everything a matter needs, in any court" intro="From the first reading of the record to the day of the hearing.">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {SERVICES.map((f) => <IconCard key={f.title} icon={f.icon} title={f.title} href={f.href}>{f.text}</IconCard>)}
        </div>
      </Section>

      {/* Sources */}
      <section className="border-y border-line bg-surface">
        <div className="mx-auto grid max-w-6xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1fr_1.6fr] lg:items-center">
          <div>
            <Eyebrow>Where the law comes from</Eyebrow>
            <h2 className="mt-3 font-display text-3xl font-semibold tracking-tight text-ink">Official sources, cited every time</h2>
            <p className="mt-3 text-ink-2">Each judgment and section links back to where it was published. Nyay Apex is independent and not affiliated with any court.</p>
          </div>
          <ul className="grid gap-3 sm:grid-cols-2">
            {SOURCES.map(([name, what]) => (
              <li key={name} className="flex items-start gap-3 rounded-2xl border border-line bg-bg p-4">
                <span className="mt-0.5 grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-brand/10 text-brand dark:text-accent"><Landmark className="h-4 w-4" /></span>
                <div><div className="font-semibold text-ink">{name}</div><div className="text-sm text-ink-2">{what}</div></div>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* How it works */}
      <Section eyebrow="How it works" title="Up and running in three steps" center>
        <ol className="relative grid gap-8 md:grid-cols-3">
          <div className="absolute left-[16%] right-[16%] top-6 hidden h-px bg-gradient-to-r from-transparent via-accent/60 to-transparent md:block" aria-hidden />
          {STEPS.map(([t, d], i) => (
            <li key={t} className="relative text-center">
              <span className="relative mx-auto grid h-12 w-12 place-items-center rounded-full bg-brand font-display text-lg font-semibold text-[#e2c25e] ring-8 ring-bg">{i + 1}</span>
              <h3 className="mt-5 text-lg font-semibold text-ink">{t}</h3>
              <p className="mx-auto mt-2 max-w-xs text-sm leading-relaxed text-ink-2">{d}</p>
            </li>
          ))}
        </ol>
      </Section>

      {/* Responsible AI */}
      <NavyBand>
        <div className="mx-auto grid max-w-6xl gap-12 px-4 py-20 sm:px-6 lg:grid-cols-[1fr_1.1fr] lg:items-center">
          <div className="relative">
            <ScalesArt className="mx-auto h-64 w-64 opacity-90" />
          </div>
          <div>
            <Eyebrow light>Responsible AI</Eyebrow>
            <h2 className="mt-3 font-display text-3xl font-semibold text-white sm:text-4xl">AI that stays in its place</h2>
            <p className="mt-3 text-[#cfd8ec]/90">Built around the Supreme Court&apos;s draft rules for the use of AI in courts: disclosure, verification and a human decision at every step.</p>
            <div className="mt-6"><TickList light items={PRINCIPLES} /></div>
            <Link href="/responsible-ai" className="mt-7 inline-flex items-center gap-1.5 text-sm font-semibold text-[#e2c25e] hover:gap-2.5">How we use AI<ArrowRight className="h-4 w-4" /></Link>
          </div>
        </div>
      </NavyBand>

      {/* FAQ */}
      <Section eyebrow="Questions" title="Frequently asked" center>
        <Faq items={FAQ} />
      </Section>

      <CtaBand title="Bring your practice on board" text="Create an account in a minute, or tell us about your chamber and we will set up a walk-through with you." />
    </Site>
  );
}
