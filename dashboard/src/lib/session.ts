import "server-only";
import { SignJWT, jwtVerify } from "jose";
import { env } from "./env";

/** `user` is the Google address that signed in. */
export type Session = { user: string };

export const SESSION_COOKIE = "dash_session";
export const SESSION_DAYS = 30;

/** GOOGLE_USERS as a list of addresses, lower case. Commas, spaces and new lines all separate them. */
export function parseEmails(raw: string): string[] {
  return raw
    .split(/[\s,;]+/)
    .map((s) => s.trim().toLowerCase())
    .filter((s) => /^[^@\s]+@[^@\s]+$/.test(s));
}

/** True when the Google address is on the list. */
export function googleAllowed(email: string): boolean {
  return parseEmails(env.googleUsers()).includes(email.trim().toLowerCase());
}

const key = () => new TextEncoder().encode(env.authSecret());

/** The session of an address Google has just vouched for (app/api/auth/google/callback). */
export async function signSession(email: string): Promise<string> {
  if (!googleAllowed(email)) throw new Error("Cannot sign a session for an address that is not in GOOGLE_USERS.");
  return new SignJWT({ via: "google" })
    .setProtectedHeader({ alg: "HS256" })
    .setSubject(email.trim().toLowerCase())
    .setIssuedAt()
    .setExpirationTime(`${SESSION_DAYS}d`)
    .sign(key());
}

/** The list is asked again on every request, so taking an address off GOOGLE_USERS signs it out at once. A cookie from
 * the days of names and passwords carries no `via` and is refused. */
export async function readSession(token: string | undefined): Promise<Session | null> {
  if (!token) return null;
  try {
    const { payload } = await jwtVerify(token, key());
    if (payload.via !== "google" || !payload.sub) return null;
    return googleAllowed(payload.sub) ? { user: payload.sub } : null;
  } catch {
    return null;
  }
}
