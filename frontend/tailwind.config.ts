import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: { 50: "#eef7fb", 100: "#d5ecf5", 200: "#a9d7ea", 300: "#72bcdb", 400: "#3f9cc6", 500: "#1f7fab", 600: "#16668c", 700: "#135372", 800: "#13455e", 900: "#123a4f" },
        teal: { 50: "#ecfaf7", 100: "#cff2ea", 500: "#14a38b", 600: "#0f8572", 700: "#0f6a5c" },
        ink: { 50: "#f7f9fb", 100: "#eef2f6", 200: "#dde4eb", 300: "#c3ced9", 400: "#94a3b4", 500: "#6b7b8e", 600: "#4f5e70", 700: "#3b4859", 800: "#273242", 900: "#141c27" },
        danger: { 50: "#fef2f2", 100: "#fee2e2", 600: "#c81e1e", 700: "#a51616", 800: "#831414" },
        warn: { 50: "#fffbeb", 100: "#fef3c7", 600: "#b45309", 700: "#92400e" },
      },
      fontFamily: { sans: ["Inter", "Noto Sans Myanmar", "Padauk", "system-ui", "sans-serif"] },
      boxShadow: { card: "0 1px 2px rgba(20,28,39,.04), 0 4px 16px rgba(20,28,39,.06)" },
      // Skeletons stay invisible for a moment first, so a fast response never flashes them.
      keyframes: { skeletonIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } } },
      animation: { skeletonIn: "skeletonIn 250ms ease-out 150ms both" },
      borderRadius: { xl2: "1.125rem" },
    },
  },
  plugins: [],
};
export default config;
