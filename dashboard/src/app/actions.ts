"use server";

import { redirect } from "next/navigation";
import { clearSessionCookie } from "@/lib/auth";

// Signing in has no action here: it is a round trip to Google (app/api/auth/google).
export async function logout() {
  await clearSessionCookie();
  redirect("/login");
}
