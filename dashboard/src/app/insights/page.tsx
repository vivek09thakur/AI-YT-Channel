import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { Suspense } from "react";
import { Insights } from "@/components/Insights";
import { Loading } from "@/components/Loading";
import { Problem } from "@/components/Problem";
import { Shell } from "@/components/Shell";
import { getSession } from "@/lib/auth";
import { readNotes } from "@/lib/github";
import { compact } from "@/lib/meter";
import { GROUPS } from "@/lib/model";
import type { NotesFile } from "@/lib/notes";
import { loadOverview } from "@/lib/state";

export const metadata: Metadata = { title: "Insights" };

export default function Page() {
  return (
    <Suspense fallback={<Loading current="insights">Loading the numbers from GitHub</Loading>}>
      <InsightsPage />
    </Suspense>
  );
}

async function InsightsPage() {
  const session = await getSession();
  if (!session) redirect("/login");

  let overview;
  let notes: NotesFile[];
  try {
    const [o, files] = await Promise.all([loadOverview(), Promise.all(GROUPS.map(readNotes))]);
    overview = o;
    notes = files.filter((n): n is NotesFile => n !== null && n.channel !== "");
  } catch (e) {
    return (
      <Shell current="insights" user={session.user}>
        <Problem error={e} />
      </Shell>
    );
  }

  const measured = overview.meter?.channels ?? [];
  const subscribers = measured.reduce((n, c) => n + c.numbers.subscribers, 0);
  const views = measured.reduce((n, c) => n + c.numbers.shorts_views_28d, 0);

  return (
    <Shell
      current="insights"
      user={session.user}
      summary={
        measured.length ? (
          <>
            {measured.length} YouTube channel{measured.length === 1 ? "" : "s"}, {subscribers.toLocaleString("en-IN")} subscribers, {compact(views)} Shorts views in 28 days
          </>
        ) : undefined
      }
    >
      <Insights overview={overview} notes={notes} />
    </Shell>
  );
}
