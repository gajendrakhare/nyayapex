"use client";

import { X } from "lucide-react";
import { useEffect, useState } from "react";

const NUMBER = "917982528979"; // Nyay Apex WhatsApp, +91 79825 28979
const SHOWN = "+91 79825 28979";
const GREETING = "Hello Nyay Apex, I have a question about ";

function WaIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" aria-hidden className={className} fill="currentColor">
      <path d="M16.04 3C8.86 3 3.02 8.83 3.02 16c0 2.29.6 4.53 1.74 6.5L3 29l6.68-1.75A13 13 0 0 0 16.04 29C23.2 29 29.04 23.17 29.04 16S23.2 3 16.04 3Zm0 23.62c-1.98 0-3.92-.53-5.62-1.54l-.4-.24-3.96 1.04 1.06-3.86-.26-.4a10.6 10.6 0 0 1-1.63-5.62c0-5.86 4.78-10.63 10.64-10.63S26.67 10.14 26.67 16c0 5.86-4.77 10.62-10.63 10.62Zm5.83-7.96c-.32-.16-1.89-.93-2.18-1.04-.29-.1-.5-.16-.72.16-.21.32-.83 1.04-1.01 1.25-.19.21-.37.24-.69.08-.32-.16-1.35-.5-2.57-1.59-.95-.85-1.59-1.9-1.78-2.22-.19-.32-.02-.49.14-.65.14-.14.32-.37.48-.56.16-.19.21-.32.32-.53.1-.21.05-.4-.03-.56-.08-.16-.72-1.73-.98-2.37-.26-.62-.52-.54-.72-.55h-.61c-.21 0-.56.08-.85.4-.29.32-1.12 1.09-1.12 2.66s1.14 3.09 1.3 3.3c.16.21 2.25 3.43 5.45 4.81.76.33 1.35.53 1.82.67.76.24 1.46.21 2.01.13.61-.09 1.89-.77 2.16-1.52.27-.75.27-1.39.19-1.52-.08-.13-.29-.21-.61-.37Z" />
    </svg>
  );
}

/** A WhatsApp chat button on every page of the public website: a small window, then the chat opens in WhatsApp. */
export function WhatsAppChat() {
  const [open, setOpen] = useState(false);
  const [teaser, setTeaser] = useState(false);

  // a one-line hint once per visit, a few seconds in; never over the open window
  useEffect(() => {
    if (sessionStorage.getItem("nyay.waHint")) return;
    const t = setTimeout(() => { setTeaser(true); sessionStorage.setItem("nyay.waHint", "1"); }, 7000);
    return () => clearTimeout(t);
  }, []);

  const href = `https://wa.me/${NUMBER}?text=${encodeURIComponent(GREETING)}`;

  return (
    <div className="fixed bottom-4 right-4 z-40 flex flex-col items-end gap-3 print:hidden sm:bottom-6 sm:right-6">
      {open && (
        <div role="dialog" aria-label="Chat with Nyay Apex on WhatsApp"
          className="w-[min(20rem,calc(100vw-2rem))] overflow-hidden rounded-2xl border border-line bg-surface shadow-[0_18px_48px_-12px_rgba(11,45,107,0.35)]">
          <div className="flex items-center gap-3 bg-[#075e54] px-4 py-3 text-white">
            <span className="grid h-9 w-9 place-items-center rounded-full bg-white/15"><WaIcon className="h-5 w-5" /></span>
            <div className="min-w-0 flex-1">
              <div className="text-sm font-semibold">Nyay Apex</div>
              <div className="text-xs text-white/80">Chat with us on WhatsApp</div>
            </div>
            <button type="button" onClick={() => setOpen(false)} aria-label="Close" className="rounded-full p-1 text-white/80 hover:bg-white/15 hover:text-white">
              <X className="h-4 w-4" />
            </button>
          </div>
          <div className="space-y-3 bg-[#efeae2] px-4 py-4 dark:bg-surface-2">
            <p className="w-fit max-w-[90%] rounded-xl rounded-tl-sm bg-white px-3 py-2 text-sm leading-snug text-[#111b21] shadow-sm">
              Namaste! Questions about Nyay Apex: an account, a demo for your chamber, or how a feature works? Message us on WhatsApp.
            </p>
            <a href={href} target="_blank" rel="noopener noreferrer" onClick={() => setOpen(false)}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#25d366] px-4 py-2.5 text-sm font-semibold text-[#0b2e1a] hover:brightness-95">
              <WaIcon className="h-4 w-4" />Start chat on WhatsApp</a>
            <p className="text-center text-[11px] leading-snug text-[#54656f] dark:text-muted">{SHOWN} · Help with Nyay Apex only; we do not give legal advice over chat.</p>
          </div>
        </div>
      )}

      {teaser && !open && (
        <div className="relative flex max-w-[15rem] items-start gap-2 rounded-xl border border-line bg-surface px-3 py-2 text-xs text-ink shadow-lg">
          <button type="button" onClick={() => { setTeaser(false); setOpen(true); }} className="text-left">Questions? <b>Chat with us on WhatsApp</b></button>
          <button type="button" onClick={() => setTeaser(false)} aria-label="Dismiss" className="text-muted hover:text-ink"><X className="h-3.5 w-3.5" /></button>
        </div>
      )}

      <button type="button" onClick={() => { setOpen(!open); setTeaser(false); }} aria-expanded={open}
        aria-label={open ? "Close WhatsApp chat" : "Chat with Nyay Apex on WhatsApp"}
        className="grid h-14 w-14 place-items-center rounded-full bg-[#25d366] text-white shadow-[0_10px_28px_-6px_rgba(37,211,102,0.6)] transition hover:scale-105 focus:outline-none focus-visible:ring-4 focus-visible:ring-[#25d366]/40">
        {open ? <X className="h-6 w-6" /> : <WaIcon className="h-7 w-7" />}
      </button>
    </div>
  );
}
