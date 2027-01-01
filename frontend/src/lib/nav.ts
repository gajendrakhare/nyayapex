import {
  BadgeCheck, BarChart3, BookOpen, BookOpenCheck, Briefcase, Banknote, Building2, FolderOpen, FileCheck2, FileQuestionMark, FileSearch, FileSignature, FileText, Fingerprint, Gavel, GitCompareArrows, GraduationCap, HandHeart, House,
  Landmark, Languages, LayoutDashboard, Library, MessageCircleQuestionMark, MessagesSquare, PenLine, Scale, ScrollText, ShieldCheck, UserRoundSearch, Users,
} from "lucide-react";
import type { Me } from "./api";

type Item = { href: string; label: string; icon: typeof LayoutDashboard; feature: string };

export const NAV: { group: string; items: Item[] }[] = [
  {
    // Individual accounts: a person following their own case
    group: "My legal desk",
    items: [
      { href: "/desk", label: "Home", icon: House, feature: "personal" },
      { href: "/my-cases", label: "My cases", icon: Briefcase, feature: "personal" },
      { href: "/understand", label: "Understand a document", icon: FileQuestionMark, feature: "personal" },
      { href: "/ask", label: "Ask about the law", icon: MessageCircleQuestionMark, feature: "personal" },
      { href: "/evidence-certificate", label: "Electronic evidence certificate", icon: Fingerprint, feature: "personal" },
      { href: "/cheque-bounce", label: "Cheque bounce help", icon: Banknote, feature: "personal" },
      { href: "/agreements", label: "Agreements & deeds", icon: FileSignature, feature: "personal" },
      { href: "/advocates", label: "Find an advocate", icon: UserRoundSearch, feature: "personal" },
    ],
  },
  {
    group: "Consultations",
    items: [
      { href: "/consults", label: "Consultations", icon: MessagesSquare, feature: "consults" },
      { href: "/public-profile", label: "My public profile", icon: BadgeCheck, feature: "advocate_profile" },
    ],
  },
  {
    group: "Learn",
    items: [
      { href: "/legal-words", label: "Legal words", icon: Languages, feature: "personal" },
      { href: "/legal-help", label: "Free legal help", icon: HandHeart, feature: "personal" },
    ],
  },
  {
    group: "My matters",
    items: [{ href: "/portal", label: "My matters", icon: FolderOpen, feature: "portal" }],
  },
  {
    group: "Overview",
    items: [
      { href: "/dashboard", label: "Chamber Dashboard", icon: LayoutDashboard, feature: "dashboard" },
      { href: "/learn", label: "Start here", icon: GraduationCap, feature: "learn" },
    ],
  },
  {
    group: "Research",
    items: [
      { href: "/research", label: "Legal Research", icon: FileSearch, feature: "research" },
      { href: "/precedent", label: "Precedent Validator", icon: Scale, feature: "precedent" },
      { href: "/citations", label: "Citation Manager", icon: Library, feature: "citations" },
      { href: "/law", label: "Bare Acts", icon: BookOpen, feature: "law" },
    ],
  },
  {
    group: "Drafting & Filing",
    items: [
      { href: "/documents", label: "Document Intelligence", icon: FileText, feature: "documents" },
      { href: "/contradictions", label: "Contradictions & Omissions", icon: GitCompareArrows, feature: "documents" },
      { href: "/drafting", label: "Drafting Assistant", icon: PenLine, feature: "drafting" },
      { href: "/compliance", label: "Registry Compliance", icon: ShieldCheck, feature: "compliance" },
      { href: "/evidence-certificate", label: "Evidence Certificate (s.63 BSA)", icon: Fingerprint, feature: "drafting" },
      { href: "/cheque-bounce", label: "Cheque Bounce Kit (s.138)", icon: Banknote, feature: "drafting" },
    ],
  },
  {
    group: "Agreements",
    items: [
      { href: "/agreements", label: "Agreement Drafting", icon: FileSignature, feature: "drafting" },
      { href: "/agreement-review", label: "Agreement Review", icon: FileCheck2, feature: "drafting" },
    ],
  },
  {
    group: "Practice",
    items: [
      { href: "/cases", label: "Cases & Hearings", icon: Briefcase, feature: "cases" },
      { href: "/chamber", label: "Registry & Files", icon: Building2, feature: "cases" },
      { href: "/district-guide", label: "District Courts Guide", icon: Landmark, feature: "cases" },
      { href: "/courtroom", label: "Courtroom Assistant", icon: Gavel, feature: "courtroom" },
    ],
  },
  {
    group: "Admin",
    items: [
      { href: "/team", label: "Team & Roles", icon: Users, feature: "team" },
      { href: "/usage", label: "AI Usage & Cost", icon: BarChart3, feature: "usage" },
      { href: "/ai-log", label: "AI Register", icon: ScrollText, feature: "research" },
      { href: "/admin", label: "Verifications", icon: BadgeCheck, feature: "platform_admin" },
    ],
  },
];

export function navFor(user: Me | null) {
  const allowed = new Set([...(user?.features ?? []), ...(user?.is_platform_admin ? ["platform_admin"] : []),
    ...(user?.workspace?.type === "student" ? ["learn"] : [])]);
  const personal = allowed.has("personal");
  // a company's legal team works mostly on agreements: that section comes right after the dashboard
  const order = user?.workspace?.type === "corporate"
    ? [...NAV.filter((s) => s.group === "Overview"), ...NAV.filter((s) => s.group === "Agreements"), ...NAV.filter((s) => s.group !== "Overview" && s.group !== "Agreements")]
    : NAV;
  return order.map((s) => ({
    ...s,
    // Individuals see Bare Acts among their own tools, not under the professionals' "Research" heading
    group: personal && s.group === "Research" ? "Read the law" : s.group,
    items: s.items.filter((i) => allowed.has(i.feature)),
  })).filter((s) => s.items.length);
}

/** Feature required for a path (undefined = no restriction beyond login). */
export function featureForPath(pathname: string): string | undefined {
  if (pathname.startsWith("/matter") || pathname.startsWith("/filing")) return "cases";
  if (pathname.startsWith("/portal")) return "portal";
  if (pathname.startsWith("/learn")) return undefined; // a plain page of links, open to any signed-in member
  if (pathname.startsWith("/evidence-certificate") || pathname.startsWith("/cheque-bounce")) return undefined; // individuals and professionals alike
  // individuals draft the everyday deeds there too (the server limits them to those formats)
  if (pathname === "/agreements" || pathname.startsWith("/agreements/")) return undefined;
  for (const s of NAV) for (const i of s.items) {
    if (pathname.startsWith(i.href)) return i.feature;
  }
}

export const PUBLIC_PATHS = ["/login"];
/** The public website: open to everyone, logged in or not, rendered without the app's sidebar. */
export const SITE_PATHS = ["/", "/features", "/individuals", "/advocates", "/advocate", "/about", "/contact", "/responsible-ai", "/privacy", "/terms"];
export const BARE_PATHS = ["/login", "/onboarding"]; // rendered without sidebar/topbar

export const BRAND = { name: "Nyay Apex", tagline: "Legal practice suite for every court", icon: BookOpenCheck };
