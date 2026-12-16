/** Nyay Apex's official social media pages, with simple inline icons (lucide has no brand icons). */
export const SOCIAL = [
  { name: "LinkedIn", href: "https://www.linkedin.com/company/nyay-apex/" },
  { name: "Facebook", href: "https://www.facebook.com/profile.php?id=61596464963303" },
  { name: "Instagram", href: "https://www.instagram.com/nyayapex/" },
  { name: "YouTube", href: "https://www.youtube.com/@Nyayapex" },
  { name: "X", href: "https://x.com/nyayapex" },
] as const;

function Icon({ name }: { name: (typeof SOCIAL)[number]["name"] }) {
  const common = { viewBox: "0 0 24 24", className: "h-[18px] w-[18px]", "aria-hidden": true } as const;
  switch (name) {
    case "LinkedIn":
      return (
        <svg {...common} fill="currentColor">
          <rect x="2" y="2" width="20" height="20" rx="3.5" />
          <rect x="6" y="10" width="2.6" height="8" rx="0.4" fill="var(--social-bg, #06163a)" />
          <circle cx="7.3" cy="6.9" r="1.5" fill="var(--social-bg, #06163a)" />
          <path d="M10.8 10h2.5v1.2c.5-.8 1.5-1.4 2.8-1.4 2.2 0 3.1 1.4 3.1 3.8V18h-2.6v-4c0-1.2-.4-1.9-1.4-1.9-1.1 0-1.8.8-1.8 2V18h-2.6Z" fill="var(--social-bg, #06163a)" />
        </svg>
      );
    case "Facebook":
      return (
        <svg {...common} fill="currentColor">
          <circle cx="12" cy="12" r="10" />
          <path d="M13.2 22v-7.2h2.4l.4-2.8h-2.8v-1.8c0-.8.3-1.4 1.4-1.4h1.5V6.3c-.3 0-1.2-.1-2.2-.1-2.2 0-3.6 1.3-3.6 3.7V12H8v2.8h2.3V22Z" fill="var(--social-bg, #06163a)" />
        </svg>
      );
    case "Instagram":
      return (
        <svg {...common} fill="none" stroke="currentColor" strokeWidth="2">
          <rect x="3" y="3" width="18" height="18" rx="5" />
          <circle cx="12" cy="12" r="4" />
          <circle cx="17.3" cy="6.7" r="0.9" fill="currentColor" stroke="none" />
        </svg>
      );
    case "YouTube":
      return (
        <svg {...common} fill="currentColor">
          <rect x="1.5" y="5" width="21" height="14" rx="4" />
          <path d="M10 9v6l5.2-3Z" fill="var(--social-bg, #06163a)" />
        </svg>
      );
    case "X":
      return (
        <svg {...common} fill="currentColor">
          <path d="M17.75 3h3.07l-6.7 7.66L22 21h-6.17l-4.83-6.32L5.47 21H2.4l7.17-8.2L2 3h6.33l4.37 5.77Zm-1.08 16.18h1.7L7.4 4.73H5.58Z" />
        </svg>
      );
  }
}

/** Round icon links; `light` for dark backgrounds such as the footer. */
export function SocialLinks({ className = "" }: { className?: string }) {
  return (
    <ul className={`flex flex-wrap gap-2 ${className}`} aria-label="Nyay Apex on social media">
      {SOCIAL.map((s) => (
        <li key={s.name}>
          <a href={s.href} target="_blank" rel="noopener noreferrer" aria-label={`Nyay Apex on ${s.name}`} title={s.name}
            className="grid h-9 w-9 place-items-center rounded-full border border-white/15 bg-white/5 text-[#cfd8ec] transition hover:border-[#d4af37]/60 hover:bg-[#d4af37] hover:text-[#0b2d6b] [--social-bg:#0b1d45] hover:[--social-bg:#d4af37]">
            <Icon name={s.name} />
          </a>
        </li>
      ))}
    </ul>
  );
}
