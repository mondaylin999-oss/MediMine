export const LANG_COOKIE = "mm_lang";

export type Lang = "en" | "my";

/** Only the two shipped languages are accepted, so a stale or edited cookie cannot break rendering. */
export function parseLang(value: string | null | undefined): Lang {
  return value === "my" ? "my" : "en";
}
