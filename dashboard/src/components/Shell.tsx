import Link from "next/link";
import { Suspense, type ReactNode } from "react";
import type { IconType } from "react-icons";
import { FiActivity, FiBarChart2, FiBookOpen, FiGrid, FiKey, FiLogIn, FiLogOut, FiShare2 } from "react-icons/fi";
import { logout } from "@/app/actions";
import { getSession } from "@/lib/auth";
import { Logo } from "./Logo";
import { ThemeToggle } from "./ThemeToggle";

export type Section = "board" | "insights" | "runs" | "wiring" | "secrets" | "docs";
/** What the dot before the summary says: all well, something running, something to look at. */
export type Tone = "ok" | "busy" | "bad";

const PAGES: { id: Section; href: string; label: string; Icon: IconType }[] = [
  { id: "board", href: "/", label: "Board", Icon: FiGrid },
  { id: "insights", href: "/insights", label: "Insights", Icon: FiBarChart2 },
  { id: "runs", href: "/runs", label: "Runs", Icon: FiActivity },
  { id: "wiring", href: "/wiring", label: "Wiring", Icon: FiShare2 },
  { id: "secrets", href: "/secrets", label: "Secrets", Icon: FiKey },
  { id: "docs", href: "/docs", label: "Docs", Icon: FiBookOpen },
];

function Pages({ current, only }: { current: Section; only?: Section }) {
  return PAGES.filter((p) => !only || p.id === only).map(({ id, href, label, Icon }) => (
    <Link key={id} href={href} className="nav-icon" aria-label={label} title={label} aria-current={id === current ? "page" : undefined}>
      <Icon aria-hidden />
    </Link>
  ));
}

function SignOut({ user }: { user?: string }) {
  return (
    <form action={logout}>
      <button type="submit" className="nav-icon" aria-label="Sign out" title={user ? `Sign out ${user}` : "Sign out"}>
        <FiLogOut aria-hidden />
      </button>
    </form>
  );
}

// The docs open for anyone with the link. The other pages and Sign out are offered only to someone who is signed in.
async function OpenPages({ current }: { current: Section }) {
  return <Pages current={current} only={(await getSession()) ? undefined : "docs"} />;
}

async function OpenEnd() {
  const session = await getSession();
  if (session) return <SignOut user={session.user} />;
  return (
    <Link href="/login" className="nav-icon" aria-label="Sign in" title="Sign in">
      <FiLogIn aria-hidden />
    </Link>
  );
}

/**
 * The frame of every page, the same as GWUA's: the pages down the left as icons under the logo, always there, and a
 * slim bar on top with the page name and one line about the day.
 * `open` marks a page that needs no sign-in; `heading` is false where the page brings a first heading of its own.
 */
export function Shell({
  current,
  user,
  open = false,
  heading = true,
  summary,
  tone,
  children,
}: {
  current: Section;
  user?: string;
  open?: boolean;
  heading?: boolean;
  summary?: ReactNode;
  tone?: Tone;
  children: ReactNode;
}) {
  const Name = heading ? "h1" : "p";
  return (
    <div className="shell">
      <nav className="sidebar" aria-label="Pages">
        <Link href={open ? "/docs" : "/"} className="wordmark" aria-label={open ? "AI YT Channel, open the docs" : "AI YT Channel, open the board"} title="AI YT Channel">
          <Logo />
        </Link>
        {open ? (
          <Suspense fallback={<Pages current={current} only="docs" />}>
            <OpenPages current={current} />
          </Suspense>
        ) : (
          <Pages current={current} />
        )}
        <span className="grow" />
        <ThemeToggle className="nav-icon" />
        {open ? (
          <Suspense fallback={null}>
            <OpenEnd />
          </Suspense>
        ) : (
          <SignOut user={user} />
        )}
      </nav>
      <header className="topbar">
        <Name className="topbar-name">{PAGES.find((p) => p.id === current)!.label}</Name>
        {summary && (
          <p className={tone ? `sum sum-${tone}` : "sum"} role={tone ? "status" : undefined}>
            {summary}
          </p>
        )}
      </header>
      <div className="body">{children}</div>
    </div>
  );
}
