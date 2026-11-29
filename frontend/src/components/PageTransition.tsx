"use client";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

/** Short entrance on every route change, so navigation never cuts straight to a new page. */
export default function PageTransition({ children }: { children: ReactNode }) {
  const path = usePathname();
  return <div key={path} className="animate-pageIn">{children}</div>;
}
