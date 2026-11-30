import type { Dict } from "@/locales/en";
import { dict } from "./dict";

// The backend answers with an English `detail` string. Every message it can send is mapped to a copy key
// so the UI never falls back to English, and unknown messages (a newer backend) fall back by status.
type Key = keyof Dict["apiErrors"];

const EXACT: Record<string, Key> = {
  // auth + session (deps.py, auth.py)
  "Invalid or expired token": "sessionInvalid",
  "Account not active": "accountInactive",
  "Authentication required": "authRequired",
  "Insufficient permissions": "forbidden",
  "Incorrect email or password": "invalidCredentials",
  "An account with this email already exists": "emailTaken",
  // assessments (deps.py, assessments.py)
  "Assessment not found": "assessmentNotFound",
  "Invalid age group": "invalidAgeGroup",
  "Expected true/false": "invalidAnswer",
  "Question refers to a symptom that is not reported": "invalidAnswer",
  "Duration must be a number of days": "durationInvalid",
  "Duration out of range": "durationRange",
  "No results yet. Call /analyze first.": "noResults",
  "No results yet": "noResults",
  // knowledge, medicines, healthcare
  "Condition not found": "conditionNotFound",
  "Medicine not found": "medicineNotFound",
  "One or more medicines not found": "medicinesNotFound",
  "Provide at least one medicine": "noMedicine",
  "Unknown category": "unknownCategory",
  // admin (admin.py), users.py
  "Not found": "notFound",
  "Unknown entity type": "unknownEntity",
  "Entity is not reviewable": "notReviewable",
  "Only authorised reviewers can approve clinical content": "reviewerOnly",
  "You cannot approve content you edited. A different reviewer must approve it.": "selfApprove",
  "definition.match_any must be a non-empty list": "badRule",
  "Only an approved version can be activated": "versionNotApproved",
  "You cannot remove your own admin role": "ownAdminRole",
  // framework level (main.py, rate_limit.py)
  "Invalid request": "invalidRequest",
  "Something went wrong. Please try again.": "serverError",
  "Too many requests. Please wait a moment.": "rateLimited",
};

// Messages that embed a value, e.g. f"Unknown question {key}" / f"Invalid answer for {key}".
const PREFIXES: [string, Key][] = [["Unknown question ", "invalidAnswer"], ["Invalid answer for ", "invalidAnswer"]];

const BY_STATUS: Record<number, Key> = {
  400: "invalidRequest",
  401: "sessionInvalid",
  403: "forbidden",
  404: "notFound",
  422: "invalidRequest",
  429: "rateLimited",
};

export function localizeApiError(status: number, message: string | null): string {
  const text = message?.trim() ?? "";
  const key =
    EXACT[text] ??
    PREFIXES.find(([prefix]) => text.startsWith(prefix))?.[1] ??
    BY_STATUS[status] ??
    (status >= 500 ? "serverError" : "generic");
  return dict().apiErrors[key];
}
