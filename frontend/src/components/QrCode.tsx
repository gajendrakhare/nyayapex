"use client";

import { Download } from "lucide-react";
import QRCode from "qrcode";
import { useEffect, useState } from "react";

/** A QR code for a link, drawn in the browser (the link never leaves the page), with a PNG download. */
export function QrCode({ value, size = 160, file = "nyay-apex-qr", caption, download = true }: {
  value: string; size?: number; file?: string; caption?: string; download?: boolean;
}) {
  const [src, setSrc] = useState("");
  useEffect(() => {
    let live = true;
    QRCode.toDataURL(value, { width: size * 2, margin: 1, errorCorrectionLevel: "M", color: { dark: "#0b2d6b", light: "#ffffff" } })
      .then((u) => { if (live) setSrc(u); })
      .catch(() => { if (live) setSrc(""); });
    return () => { live = false; };
  }, [value, size]);

  return (
    <figure className="inline-flex flex-col items-center gap-1.5">
      <div className="rounded-xl border border-line bg-white p-2" style={{ width: size + 18, height: size + 18 }}>
        {src && /* eslint-disable-next-line @next/next/no-img-element */
          <img src={src} width={size} height={size} alt={caption ? `QR code: ${caption}` : "QR code"} className="block h-full w-full" />}
      </div>
      {caption && <figcaption className="max-w-[14rem] text-center text-xs text-ink-2">{caption}</figcaption>}
      {download && src && (
        <a href={src} download={`${file}.png`} className="inline-flex items-center gap-1 text-xs font-medium text-brand hover:underline dark:text-accent">
          <Download className="h-3.5 w-3.5" />Download QR</a>
      )}
    </figure>
  );
}
