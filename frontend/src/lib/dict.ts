import en, { type Dict } from "@/locales/en";
import my from "@/locales/my";
import type { Lang } from "./lang";

// Non-React code (the API client) still needs localized copy. The provider keeps this in sync with the
// rendered language; components should keep using useI18n so they re-render on a switch.
let current: Lang = "en";
export const setDictLang = (l: Lang) => { current = l; };
export const dict = (): Dict => (current === "my" ? my : en);
