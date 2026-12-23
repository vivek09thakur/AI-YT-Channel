import { getImageProps } from "next/image";
import blink from "../../brand/logo-blink.gif";
import still from "../../brand/logo-still.png";

// GWUA's cat, the same file: it breathes, looks to each side, blinks and hops. A browser that asks for less motion
// gets the still drawing, placed in the same spot of the same frame.
export function Logo({ size = 30, className }: { size?: number; className?: string }) {
  const { props } = getImageProps({ src: blink, alt: "", width: size, height: size, unoptimized: true, loading: "eager" });
  return (
    <picture className={className ? `logo ${className}` : "logo"}>
      <source media="(prefers-reduced-motion: reduce)" srcSet={still.src} />
      <img {...props} alt="" />
    </picture>
  );
}
