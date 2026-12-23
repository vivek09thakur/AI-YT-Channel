"use client";

import { useEffect, useRef, useState } from "react";

/** Shows the real numbers of whatever chart mark is under the pointer, and keeps them up after a press. */
export function PointTip() {
  const [tip, setTip] = useState<{ text: string; x: number; y: number } | null>(null);
  const pinned = useRef(false);
  useEffect(() => {
    const find = (e: Event) => (e.target instanceof Element ? e.target.closest("[data-tip]") : null);
    const at = (el: Element, e: MouseEvent) => ({ text: el.getAttribute("data-tip") || "", x: e.clientX, y: e.clientY });
    const move = (e: PointerEvent) => {
      if (pinned.current || e.pointerType !== "mouse") return;
      const el = find(e);
      setTip(el ? at(el, e) : null);
    };
    const press = (e: MouseEvent) => {
      const el = find(e);
      pinned.current = Boolean(el);
      setTip(el ? at(el, e) : null);
    };
    const away = () => {
      pinned.current = false;
      setTip(null);
    };
    document.addEventListener("pointermove", move);
    document.addEventListener("click", press);
    window.addEventListener("scroll", away, true);
    window.addEventListener("resize", away);
    return () => {
      document.removeEventListener("pointermove", move);
      document.removeEventListener("click", press);
      window.removeEventListener("scroll", away, true);
      window.removeEventListener("resize", away);
    };
  }, []);
  if (!tip || !tip.text) return null;
  const up = tip.y > window.innerHeight - 120;
  return (
    <div className={up ? "tip tip-up" : "tip"} role="status" style={{ left: Math.max(8, Math.min(tip.x + 14, window.innerWidth - 270)), top: up ? tip.y - 12 : tip.y + 16 }}>
      {tip.text}
    </div>
  );
}
