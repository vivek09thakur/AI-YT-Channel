import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { Suspense } from "react";
import { Loading } from "@/components/Loading";
import { Problem } from "@/components/Problem";
import { Runs } from "@/components/Runs";
import { Shell } from "@/components/Shell";
import { getSession } from "@/lib/auth";
import { allActionsUrl } from "@/lib/github";
import { dailyTotals, dayTone, loadOverview } from "@/lib/state";

export const metadata: Metadata = { title: "Runs" };

export default function Page() {
  return (
    <Suspense fallback={<Loading current="runs">Loading runs from GitHub</Loading>}>
      <RunsPage />
    </Suspense>
  );
}

async function RunsPage() {
  const session = await getSession();
  if (!session) redirect("/login");

  let overview;
  try {
    overview = await loadOverview();
  } catch (e) {
    return (
      <Shell current="runs" user={session.user}>
        <Problem error={e} />
      </Shell>
    );
  }

  const { posted, target } = dailyTotals(overview.workflows);

  return (
    <Shell current="runs" user={session.user} heading={false} tone={dayTone(overview.workflows)} summary={<>{posted} of {target} videos posted today</>}>
      <Runs overview={overview} actionsUrl={allActionsUrl()} />
    </Shell>
  );
}
