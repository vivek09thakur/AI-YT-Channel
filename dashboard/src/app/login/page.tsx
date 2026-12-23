import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { Logo } from "@/components/Logo";
import { ThemeToggle } from "@/components/ThemeToggle";
import { configProblems } from "@/lib/env";
import { SigninNote } from "./SigninNote";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage() {
  const problems = configProblems();
  return (
    <div className="gate">
      <header>
        AI YT Channel
        <ThemeToggle className="btn btn-quiet btn-icon ml-auto" />
      </header>
      <main>
        <div className="gate-box">
          <Logo size={96} />
          <h1>Sign in to AI YT Channel</h1>
          <p className="gate-lead">This dashboard opens only for the Google accounts on its list.</p>
          {problems.length > 0 ? (
            <div className="rounded-[4px] bg-sindoor-tint p-4 text-[14px]">
              <p className="text-sindoor mb-1">The dashboard is not configured yet.</p>
              <p>
                Set {problems.join(", ")} in <code>dashboard/.env.local</code> or the Vercel project. See the{" "}
                <Link href="/docs/dashboard" className="text-violet underline">
                  dashboard docs
                </Link>
                .
              </p>
            </div>
          ) : (
            <>
              <a className="btn btn-primary gate-go" href="/api/auth/google">
                Sign in with Google
              </a>
              <Suspense fallback={null}>
                <SigninNote />
              </Suspense>
            </>
          )}
        </div>
      </main>
    </div>
  );
}
