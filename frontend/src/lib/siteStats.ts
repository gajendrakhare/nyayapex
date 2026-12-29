import { cacheLife } from "next/cache";
import { API_URL } from "@/lib/api";

/** Library figures for the public website, from GET /api/public/stats (counts only). */
export interface SiteStats {
  judgments: number; supreme_court: number; high_court_judgments: number; high_courts: number; tribunal_orders: number;
  acts: number; sections: number; formats: number; forums: { code: string; short: string; count: number }[];
  whats_new?: { date: string; title: string; text: string; href: string }[];
}

// Counted on 29.12.2026; used only if the API cannot be reached while the page is built or refreshed.
const FALLBACK: SiteStats = {
  judgments: 258775, supreme_court: 38691, high_court_judgments: 203811, high_courts: 9, tribunal_orders: 16266,
  acts: 201, sections: 17483, formats: 146,
  forums: [["DHC", "Delhi HC", 114922], ["SC", "Supreme Court", 38691], ["MPHC", "MP HC", 23841], ["PHHC", "P&H HC", 20584],
    ["MHC", "Madras HC", 12926], ["GHC", "Gujarat HC", 12374], ["NCLT", "NCLT", 11817], ["RHC", "Rajasthan HC", 10744],
    ["NCLAT", "NCLAT", 4449], ["AHC", "Allahabad HC", 4133], ["UKHC", "Uttarakhand HC", 2221], ["BHC", "Bombay HC", 2066]]
    .map(([code, short, count]) => ({ code: code as string, short: short as string, count: count as number })),
};

/** Refreshed at most every half hour, so the High Court imports show up on the website without a new deploy. */
export async function siteStats(): Promise<SiteStats> {
  "use cache";
  cacheLife({ revalidate: 1800, expire: 86400 });
  try {
    const r = await fetch(`${API_URL}/api/public/stats`, { signal: AbortSignal.timeout(5000) });
    if (!r.ok) return FALLBACK;
    const s = (await r.json()) as SiteStats;
    return s.judgments > 0 ? s : FALLBACK;
  } catch {
    return FALLBACK;
  }
}

/** 258775 -> "2.58 lakh"; smaller numbers in Indian grouping. Rounded down, so a figure is never overstated. */
export function lakh(n: number): string {
  return n >= 100000 ? `${(Math.floor(n / 1000) / 100).toFixed(2)} lakh` : n.toLocaleString("en-IN");
}
