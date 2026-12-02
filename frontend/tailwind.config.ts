import type { Config } from "tailwindcss";

// The one approved base curve: weighted, decelerating, never a browser default.
const easeBase = "cubic-bezier(0.22, 1, 0.36, 1)";

// Every colour is a CSS variable (see globals.css), so `.dark` swaps the whole Color System
// without a `dark:` variant on each element. Values are "r g b" channel triplets so opacity works.
const v = (name: string) => `rgb(var(--${name}) / <alpha-value>)`;

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: v("surface"),
        brand: { 50: v("brand-50"), 100: v("brand-100"), 200: v("brand-200"), 300: v("brand-300"), 400: v("brand-400"),
                 500: v("brand-500"), 600: v("brand-600"), 700: v("brand-700"), 800: v("brand-800"), 900: v("brand-900") },
        teal: { 50: v("teal-50"), 100: v("teal-100"), 500: v("teal-500"), 600: v("teal-600"), 700: v("teal-700") },
        ink: { 50: v("ink-50"), 100: v("ink-100"), 200: v("ink-200"), 300: v("ink-300"), 400: v("ink-400"),
               500: v("ink-500"), 600: v("ink-600"), 700: v("ink-700"), 800: v("ink-800"), 900: v("ink-900") },
        danger: { 50: v("danger-50"), 100: v("danger-100"), 600: v("danger-600"), 700: v("danger-700"), 800: v("danger-800") },
        warn: { 50: v("warn-50"), 100: v("warn-100"), 600: v("warn-600"), 700: v("warn-700") },
        // Overlay tokens already carry their opacity, so they are used whole.
        overlay: {
          xs: "var(--color-overlay-xs)", sm: "var(--color-overlay-sm)", md: "var(--color-overlay-md)",
          lg: "var(--color-overlay-lg)", xlg: "var(--color-overlay-xlg)", xxlg: "var(--color-overlay-xxlg)",
        },
      },
      fontFamily: {
        // Geist is the single typeface. `display` stays as an alias so older
        // screens keep the same face instead of a second family.
        sans: ["var(--font-geist-sans)", "system-ui", "sans-serif"],
        display: ["var(--font-geist-sans)", "system-ui", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "monospace"],
      },
      spacing: {
        // Spacing tokens: nothing between them, nothing outside them.
        "25": "2px", "50": "4px", "75": "8px", "100": "12px", "200": "16px",
        "300": "24px", "400": "32px", "500": "40px", "600": "48px",
        "700": "64px", "800": "80px", "900": "96px",
      },
      borderRadius: {
        // Radius tokens, Tailwind values only, plus the named steps used in code.
        xs: "2px", sm: "4px", md: "6px", lg: "8px", xl: "12px", "2xl": "16px", "3xl": "24px",
        xl2: "1rem",
      },
      boxShadow: {
        card: "0 1px 2px rgba(20,28,39,.04), 0 4px 16px rgba(20,28,39,.06)",
        lift: "0 2px 4px rgba(20,28,39,.05), 0 14px 34px -12px rgba(20,28,39,.22)",
      },
      transitionTimingFunction: { smooth: easeBase },
      // Skeletons stay invisible for a moment first, so a fast response never flashes them.
      keyframes: {
        skeletonIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        fadeUp: { "0%": { opacity: "0", transform: "translateY(24px)" }, "100%": { opacity: "1", transform: "translateY(0)" } },
        fadeIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        popIn: { "0%": { opacity: "0", transform: "scale(.97)" }, "100%": { opacity: "1", transform: "scale(1)" } },
        growX: { "0%": { transform: "scaleX(0)" }, "100%": { transform: "scaleX(1)" } },
        pageIn: { "0%": { opacity: "0", transform: "translateY(8px)" }, "100%": { opacity: "1", transform: "translateY(0)" } },
        // Composites only: the ring scales and fades, so an infinite loop never repaints the panel.
        ringPulse: { "0%": { transform: "scale(1)", opacity: "0.55" }, "70%": { transform: "scale(1.035)", opacity: "0" }, "100%": { transform: "scale(1.035)", opacity: "0" } },
      },
      animation: {
        skeletonIn: "skeletonIn 250ms ease-out 150ms both",
        fadeUp: `fadeUp 700ms ${easeBase} both`,
        fadeIn: `fadeIn 300ms ${easeBase} both`,
        popIn: `popIn 420ms ${easeBase} both`,
        growX: `growX 640ms ${easeBase} both`,
        pageIn: `pageIn 400ms ${easeBase} both`,
        ringPulse: "ringPulse 2.6s ease-out infinite",
      },
    },
  },
  plugins: [],
};
export default config;
