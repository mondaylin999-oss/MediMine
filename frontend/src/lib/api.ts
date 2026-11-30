import { localizeApiError } from "./apiErrors";
import { dict } from "./dict";

// Typed client for the MediMind FastAPI backend. No secrets live in the frontend.
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

// The API sleeps when idle on a free host and can take 30s+ to wake, so allow well over that.
const REQUEST_TIMEOUT_MS = 75_000;

// Wake the API while the first screen is being read, so a cold start does not land on a form submit.
export function warmup() {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), REQUEST_TIMEOUT_MS);
  fetch(API_URL, { cache: "no-store", signal: ctrl.signal }).catch(() => {}).finally(() => clearTimeout(timer));
}

const AUTH_ENDPOINTS = ["/auth/login", "/auth/signup"];

// A 401 on an authenticated call means the session is gone: clear it once and send the user to log in,
// remembering where they were. Credential failures on the auth endpoints are shown by the form instead.
function handleUnauthorized(path: string) {
  if (typeof window === "undefined" || AUTH_ENDPOINTS.includes(path)) return;
  sessionStorage.removeItem("mm_token");
  if (window.location.pathname === "/login" || window.location.pathname === "/signup") return;
  const next = encodeURIComponent(window.location.pathname + window.location.search);
  window.location.replace(`/login?expired=1&next=${next}`);
}

type Opts = { method?: string; body?: unknown; token?: string | null; assessmentToken?: string | null; text?: boolean };

export async function api<T = any>(path: string, opts: Opts = {}): Promise<T> {
  const headers: Record<string, string> = {};
  if (opts.body !== undefined) headers["Content-Type"] = "application/json";
  if (opts.token) headers["Authorization"] = `Bearer ${opts.token}`;
  if (opts.assessmentToken) headers["X-Assessment-Token"] = opts.assessmentToken;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), REQUEST_TIMEOUT_MS);
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, { method: opts.method ?? "GET", headers, signal: ctrl.signal,
      body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined, cache: "no-store" });
  } catch {
    throw new ApiError(0, dict().errors.offline);
  } finally { clearTimeout(timer); }
  if (res.status === 204) return undefined as T;
  if (!res.ok) {
    if (res.status === 401 && opts.token) handleUnauthorized(path);
    let detail: unknown;
    try { detail = (await res.json()).detail; } catch {}
    throw new ApiError(res.status, localizeApiError(res.status, typeof detail === "string" ? detail : null));
  }
  return (opts.text ? res.text() : res.json()) as Promise<T>;
}

// Assessment access tokens are kept in sessionStorage only (cleared when the tab closes).
export const assessmentTokens = {
  get: (id: string) => (typeof window === "undefined" ? null : sessionStorage.getItem(`mm_at_${id}`)),
  set: (id: string, t: string) => sessionStorage.setItem(`mm_at_${id}`, t),
};

export type Symptom = { code: string; name_en: string; name_my: string; present: boolean; severity: string | null;
  duration_days: number | null; onset: string | null; progression: string | null; original_text: string | null; origin: string };
export type Question = { key: string; type: "choice" | "yes_no" | "duration"; options: string[] | null; symptom_code: string | null; text_en: string; text_my: string };
export type SafetyTrigger = { rule_code: string; level: string; message_en: string; message_my: string | null; rule_review_status: string };
export type Safety = { level: "none" | "urgent" | "emergency"; triggers: SafetyTrigger[] };
export type AssessmentState = { id: string; status: string; language: string; age_group: string | null; symptoms: Symptom[];
  contradictions: string[]; safety: Safety; next_questions: Question[]; access_token?: string; stored_in_history: boolean;
  current_medicines: string[]; reported_allergies: string[]; extraction: null | { method: string; llm_used: boolean; llm_note: string | null; unrecognized_phrases: string[] } };
export type Named = { code: string; name_en: string; name_my: string };
export type Ref = { id: string; organization: string; title: string; url: string | null; review_status: string };
export type Match = { condition_code: string; name_en: string; name_my: string | null; description_en: string; description_my: string | null;
  score: number; score_label: string; score_breakdown: { coverage: number; explained: number; denial_penalty: number; formula: string };
  matching_symptoms: Named[]; denied_symptoms: Named[]; unexplained_symptoms: Named[]; missing_key_symptoms: Named[]; missing_other_symptoms: Named[];
  other_possible_explanations: string[]; next_steps_en: string | null; next_steps_my: string | null; references: Ref[]; review_status: string; is_demo: boolean; why_professional: string };
export type MedicineSafety = { interactions: { medicines: string[]; ingredients: string[]; severity: string; description: string; review_status: string }[];
  allergy_conflicts: { medicine_id: string; medicine: string; ingredient: string }[];
  duplicate_ingredients: { ingredient: string; medicines: string[] }[];
  unknown_medicines: string[]; contraindications: { medicine_id: string; medicine: string; items: string[] }[];
  uses_unreviewed_data: boolean; engine_version: string; notice: string;
  medicines: { id: string; generic_name: string }[]; unknown_notice?: string };
export type Result = { id: string; outcome: "emergency" | "insufficient_information" | "contradictory" | "ranked"; safety: Safety; matches: Match[];
  referral: { category: string; rule_ids: string[]; message?: string | null; contradictions?: string[] }; limitations: string[];
  uses_unreviewed_content: boolean; unreviewed_notice: string | null; emergency_contacts: { label: string; number: string; region?: string }[];
  engine_versions: Record<string, string>; insufficient_message: string | null;
  medicine_safety: MedicineSafety | null; stale: boolean; next_questions: Question[] };
