import { redirect } from "next/navigation";
import { Suspense } from "react";
import { Board } from "@/components/Board";
import { Loading } from "@/components/Loading";
import { Problem } from "@/components/Problem";
import { Shell } from "@/components/Shell";
import { getSession } from "@/lib/auth";
import { dailyTotals, dayTone, loadOverview } from "@/lib/state";

export default function Page() {
  return (
    <Suspense fallback={<Loading current="board" shape="board">Loading the board from GitHub</Loading>}>
      <BoardPage />
    </Suspense>
  );
}

async function BoardPage() {
  const session = await getSession();
  if (!session) redirect("/login");

  let overview;
  try {
    overview = await loadOverview();
  } catch (e) {
    return (
      <Shell current="board" user={session.user}>
        <Problem error={e} />
      </Shell>
    );
  }

  const ready = overview.accounts.filter((a) => a.configured).length;
  const { posted, target } = dailyTotals(overview.workflows);

  return (
    <Shell
      current="board"
      user={session.user}
      tone={dayTone(overview.workflows)}
      summary={
        <>
          {posted} of {target} videos posted today, {ready} of {overview.accounts.length} accounts ready
        </>
      }
    >
      <Board overview={overview} />
    </Shell>
  );
}
