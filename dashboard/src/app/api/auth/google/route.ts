import { NextResponse, type NextRequest } from "next/server";
import { SIGNIN_COOKIE, googleUrl, random, sealPending, signinCookie, siteOrigin } from "@/lib/google";

// GET /api/auth/google: the "Sign in with Google" button. Notes a state and a PKCE verifier in a short-lived cookie and
// sends the browser to Google; /api/auth/google/callback takes it from there.
export async function GET(req: NextRequest) {
  const origin = siteOrigin(req);
  // Start on the address Google knows, so the cookie set here is there when Google sends the browser back.
  if (req.nextUrl.origin !== origin) return NextResponse.redirect(new URL("/api/auth/google", origin));

  let res: NextResponse;
  try {
    const pending = { state: random(), verifier: random(48) };
    res = NextResponse.redirect(googleUrl(origin, pending));
    res.cookies.set(SIGNIN_COOKIE, await sealPending(pending), signinCookie());
  } catch (e) {
    console.error("google sign-in: not configured correctly", e);
    return NextResponse.redirect(new URL("/login?signin=setup", origin));
  }
  res.headers.set("Cache-Control", "no-store");
  return res;
}
