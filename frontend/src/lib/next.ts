/** Where to go after logging in / finishing onboarding (e.g. the consultation form opened from the advocate directory). */
const KEY = "nyay-next";
const safe = (p: string | null | undefined) => (p && p.startsWith("/") && !p.startsWith("//") ? p : null);

export function rememberNext(path: string | null | undefined) {
  const p = safe(path);
  if (!p) return;
  try { sessionStorage.setItem(KEY, p); } catch { /* storage blocked: the person lands on their home page instead */ }
}

export function takeNext(): string | null {
  try {
    const p = safe(sessionStorage.getItem(KEY));
    sessionStorage.removeItem(KEY);
    return p;
  } catch { return null; }
}

/** Referral code from a member's sign-up link: kept for 30 days on this device, so it survives a visit to other pages first. */
const REF = "nyay-ref";
const cleanRef = (v: string | null | undefined) => (v ?? "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 16);

export function rememberRef(code: string | null | undefined) {
  const c = cleanRef(code);
  if (!c) return;
  try { localStorage.setItem(REF, JSON.stringify({ c, t: Date.now() })); } catch { /* storage blocked: the referral is not recorded */ }
}

export function storedRef(): string | undefined {
  try {
    const v = JSON.parse(localStorage.getItem(REF) ?? "null") as { c?: string; t?: number } | null;
    if (v?.c && v.t && Date.now() - v.t < 30 * 864e5) return cleanRef(v.c);
  } catch { /* unreadable: ignore */ }
  return undefined;
}

export function clearRef() {
  try { localStorage.removeItem(REF); } catch { /* nothing to clear */ }
}
