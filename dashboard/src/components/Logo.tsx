import { useId } from "react";

// The same drawing as app/icon.svg, inline so the eyes can blink.
const FACE =
  "M256 469C96 469 28 433 28 323C28 255 40 183 58 97C64 53 96 37 124 67L176 129C192 147 208 153 232 153L280 153C306 153 326 150 346 137L414 91C446 71 482 85 480 125C478 193 484 255 484 323C484 433 416 469 256 469Z";

export function Logo({ size = 28, className }: { size?: number; className?: string }) {
  const clip = useId();
  return (
    <svg className={className ? `logo ${className}` : "logo"} width={size} height={size} viewBox="16 20 480 480" aria-hidden="true" focusable="false">
      <clipPath id={clip}>
        <path d={FACE} />
      </clipPath>
      <g clipPath={`url(#${clip})`}>
        <rect width="256" height="380" fill="#d81b60" />
        <rect x="256" width="256" height="380" fill="#0891a0" />
        <rect y="380" width="256" height="132" fill="#ffb300" />
        <rect x="256" y="380" width="256" height="132" fill="#e64a19" />
      </g>
      <rect className="logo-eye" x="166" y="230" width="60" height="120" rx="30" fill="#fff" />
      <rect className="logo-eye" x="286" y="230" width="60" height="120" rx="30" fill="#fff" />
    </svg>
  );
}
