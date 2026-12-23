import { NextResponse, type NextRequest } from "next/server";
import { SESSION_COOKIE, googleAllowed, sessionCookie, signSession } from "@/lib/auth";
import { SIGNIN_COOKIE, googleEmail, openPending, same, signinCookie, siteOrigin } from "@/lib/google";

// GET /api/auth/google/callback: where Google sends the browser back. The state must be the one noted when the
// browser left, Google must vouch for a verified address, and that address must be in GOOGLE_USERS. Anything else
// goes back to the sign-in page with the reason; nobody is signed in by a half-finished round trip.
export async function GET(req: NextRequest) {
  const origin = siteOrigin(req);
  const done = (res: NextResponse) => {
    res.cookies.set(SIGNIN_COOKIE, "", signinCookie(0));
    res.headers.set("Cache-Control", "no-store");
    return res;
  };
  const back = (why: "cancelled" | "failed" | "notallowed" | "setup") => done(NextResponse.redirect(new URL(`/login?signin=${why}`, origin)));

  const params = req.nextUrl.searchParams;
  if (params.get("error")) return back("cancelled");
  try {
    const pending = await openPending(req.cookies.get(SIGNIN_COOKIE)?.value);
    const state = params.get("state");
    const code = params.get("code");
    if (!pending || !state || !code || !same(state, pending.state)) return back("failed");

    const email = await googleEmail(code, pending.verifier, origin);
    if (!email) return back("failed");
    if (!googleAllowed(email)) return back("notallowed");

    const res = NextResponse.redirect(new URL("/", origin));
    res.cookies.set(SESSION_COOKIE, await signSession(email), sessionCookie());
    return done(res);
  } catch (e) {
    console.error("google sign-in: not configured correctly", e);
    return back("setup");
  }
}
