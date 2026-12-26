import { useEffect, useRef } from "react";
import { paintLetter } from "../letterPaint.js";

export default function NameReveal({ text, className = "", blurOnScroll = false, hoverPaint = false, play = true }) {
  const ref = useRef(null);
  const letters = Array.from(text);

  useEffect(() => {
    if (!blurOnScroll) return undefined;
    const node = ref.current;
    if (!node) return undefined;

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) return undefined;

    const onScroll = () => {
      const progress = Math.min(1, window.scrollY / 420);
      const blur = progress * 14;
      node.style.filter = `blur(${blur}px)`;
      node.style.opacity = String(1 - progress * 0.28);
    };

    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [blurOnScroll]);

  return (
    <span ref={ref} className={`name-reveal ${play ? "is-playing" : "is-waiting"} ${className}`.trim()} aria-label={text}>
      {letters.map((letter, index) => (
        <span
          className="name-letter"
          key={`${letter}-${index}`}
          style={{ "--i": index }}
          onMouseEnter={hoverPaint ? (event) => paintLetter(event.currentTarget) : undefined}
        >
          <span aria-hidden="true">{letter === " " ? "\u00A0" : letter}</span>
        </span>
      ))}
    </span>
  );
}
