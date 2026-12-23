import "server-only";
import { createHash, randomBytes, timingSafeEqual } from "node:crypto";
import type { NextRequest } from "next/server";
import { EncryptJWT, decodeJwt, jwtDecrypt } from "jose";
import { env } from "./env";

// Sign-in with a Google account, the only way in (OAuth 2 code flow with PKCE). Google only says who is asking;
// whether that address may come in is decided by GOOGLE_USERS (session.ts googleAllowed). No Google token is kept:
// the dashboard reads nothing from the account, so the only scopes asked for are openid and email.

/** Holds the state and the PKCE verifier between leaving for Google and coming back. */
export const SIGNIN_COOKIE = "dash_signin";
const SIGNIN_MINUTES = 10;
export const signinCookie = (maxAge = SIGNIN_MINUTES * 60) => ({
  httpOnly: true,
  // Lax, because Google sends the browser back here from another site.
  sameSite: "lax" as const,
  secure: process.env.NODE_ENV === "production",
  path: "/api/auth",
  maxAge,
});

export type Pending = { state: string; verifier: string };

// A key of its own, so the sign-in cookie can never be passed off as a session.
const key = () => createHash("sha256").update(`signin:${env.authSecret()}`).digest();

export const random = (bytes = 32) => randomBytes(bytes).toString("base64url");
/** Compares two strings without telling, by how long it takes, where they differ. */
export const same = (a: string, b: string) => timingSafeEqual(createHash("sha256").update(a).digest(), createHash("sha256").update(b).digest());
const challenge = (verifier: string) => createHash("sha256").update(verifier).digest("base64url");

export function sealPending(p: Pending): Promise<string> {
  return new EncryptJWT(p).setProtectedHeader({ alg: "dir", enc: "A256GCM" }).setIssuedAt().setExpirationTime(`${SIGNIN_MINUTES}m`).encrypt(key());
}

export async function openPending(token: string | undefined): Promise<Pending | null> {
  if (!token) return null;
  try {
    const { payload } = await jwtDecrypt(token, key());
    return typeof payload.state === "string" && typeof payload.verifier === "string" ? { state: payload.state, verifier: payload.verifier } : null;
  } catch {
    return null;
  }
}

/** The address the dashboard is served from. On Vercel that is the production domain, whichever deployment answered:
 * it is the one address registered with Google, and the cookies of a sign-in have to stay on one host. */
export function siteOrigin(req: NextRequest): string {
  const host = process.env.VERCEL_PROJECT_PRODUCTION_URL;
  return host ? `https://${host}` : req.nextUrl.origin;
}

/** Where Google sends the browser back to. Must be listed, letter for letter, on the OAuth client. */
export const callbackUrl = (origin: string) => `${origin}/api/auth/google/callback`;

export function googleUrl(origin: string, p: Pending): string {
  const url = new URL("https://accounts.google.com/o/oauth2/v2/auth");
  url.search = new URLSearchParams({
    client_id: env.googleClientId(),
    redirect_uri: callbackUrl(origin),
    response_type: "code",
    scope: "openid email",
    state: p.state,
    code_challenge: challenge(p.verifier),
    code_challenge_method: "S256",
    access_type: "online",
    // Several people use this dashboard, so Google always asks which account.
    prompt: "select_account",
  }).toString();
  return url.toString();
}

/** Trades the code for Google's answer and returns the verified address, lower case, or null. */
export async function googleEmail(code: string, verifier: string, origin: string): Promise<string | null> {
  const clientId = env.googleClientId();
  let idToken: unknown;
  try {
    const answer = await fetch("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        code,
        client_id: clientId,
        client_secret: env.googleClientSecret(),
        redirect_uri: callbackUrl(origin),
        grant_type: "authorization_code",
        code_verifier: verifier,
      }).toString(),
      cache: "no-store",
      signal: AbortSignal.timeout(10_000),
    });
    if (!answer.ok) return null;
    idToken = ((await answer.json()) as { id_token?: unknown }).id_token;
  } catch {
    return null;
  }
  if (typeof idToken !== "string") return null;
  try {
    // The ID token came straight from Google over TLS in answer to our own code, so its claims can be read as they are.
    const who = decodeJwt(idToken);
    const issuer = who.iss === "https://accounts.google.com" || who.iss === "accounts.google.com";
    const forUs = who.aud === clientId || (Array.isArray(who.aud) && who.aud.includes(clientId));
    if (!issuer || !forUs || typeof who.exp !== "number" || who.exp * 1000 <= Date.now()) return null;
    if (who.email_verified !== true || typeof who.email !== "string") return null;
    return who.email.trim().toLowerCase();
  } catch {
    return null;
  }
}
