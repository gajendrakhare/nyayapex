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
