"use client";

import { useSearchParams } from "next/navigation";

// Why the last try with Google ended back here; the callback route passes the reason as ?signin=.
const WHY: Record<string, string> = {
  notallowed: "That Google account is not on this dashboard's list. Sign in with one that is, or ask the owner to add yours.",
  cancelled: "The sign-in was cancelled.",
  failed: "The sign-in did not finish. Try again.",
  setup: "Google sign-in is not set up correctly on this server. Check the server logs.",
};

export function SigninNote() {
  const why = WHY[useSearchParams().get("signin") ?? ""];
  return why ? (
    <p className="field-error" role="alert">
      {why}
    </p>
  ) : null;
}
