import { useId } from "react";

/** MediMind mark: medical cross with a pulse line, on a brand→teal tile. */
export default function Logo({ size = 32, className }: { size?: number; className?: string }) {
  const id = useId().replace(/:/g, "");
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true" focusable="false" className={className}>
      <defs>
        <linearGradient id={`mm-bg-${id}`} x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#1f7fab" />
          <stop offset="1" stopColor="#14a38b" />
        </linearGradient>
      </defs>
      <rect width="64" height="64" rx="16" fill={`url(#mm-bg-${id})`} />
      <path d="M26 12h12a2 2 0 0 1 2 2v10h10a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H40v10a2 2 0 0 1-2 2H26a2 2 0 0 1-2-2V40H14a2 2 0 0 1-2-2V26a2 2 0 0 1 2-2h10V14a2 2 0 0 1 2-2z" fill="#fff" />
      <path d="M14 32h10l3-6 5 13 4-10 2 3h12" fill="none" stroke="#16668c" strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
