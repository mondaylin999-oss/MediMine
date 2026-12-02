"use client";
import { Fragment, useEffect, useRef, useState, type ReactNode } from "react";
import { cx } from "./ui";

/** One word of the tagline: muted until it crosses the trigger line, then full colour. */
function Word({ children, index }: { children: ReactNode; index: number }) {
  const ref = useRef<HTMLSpanElement>(null);
  const [on, setOn] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (typeof IntersectionObserver === "undefined") { setOn(true); return; }
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setOn(true); io.disconnect(); }
    }, { threshold: 0.6, rootMargin: "0px 0px -12% 0px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <span ref={ref}
      className={cx("tagline-word inline-block transition-opacity duration-500 ease-smooth", on ? "opacity-100" : "opacity-30")}
      style={{ transitionDelay: `${Math.min(index * 60, 400)}ms` }}>
      {children}
    </span>
  );
}

/**
 * The mandatory tagline moment. Each word activates in reading order as it enters the
 * viewport, on the base curve. Reduced motion shows the final text immediately.
 */
export default function TaglineReveal({ text, className }: { text: string; className?: string }) {
  const lines = text.split("\n");
  let index = 0;
  return (
    <p className={className}>
      <span className="sr-only">{text.replace("\n", " ")}</span>
      <span aria-hidden="true">
        {lines.map((line, li) => {
          const words = line.split(" ");
          return (
            <span key={li} className="block">
              {words.map((word, wi) => (
                <Fragment key={wi}>
                  <Word index={index++}>{word}</Word>
                  {wi < words.length - 1 ? " " : null}
                </Fragment>
              ))}
            </span>
          );
        })}
      </span>
    </p>
  );
}
