import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { Suspense } from "react";
import { Loading } from "@/components/Loading";
import { Problem } from "@/components/Problem";
import { Shell } from "@/components/Shell";
import { Wiring } from "@/components/Wiring";
import { getSession } from "@/lib/auth";
import { loadWiringLive } from "@/lib/state";
import { EDGES, INPUTS, WORKFLOW_NODES } from "@/lib/wiring";

export const metadata: Metadata = { title: "Wiring" };

export default function Page() {
  return (
    <Suspense fallback={<Loading current="wiring" shape="board">Reading secret names from GitHub</Loading>}>
      <WiringPage />
    </Suspense>
  );
}

async function WiringPage() {
  const session = await getSession();
  if (!session) redirect("/login");
  let live;
  try {
    live = await loadWiringLive();
  } catch (e) {
    return (
      <Shell current="wiring" user={session.user}>
        <Problem error={e} />
      </Shell>
    );
  }
  return (
    <Shell
      current="wiring"
      user={session.user}
      summary={
        <>
          {INPUTS.length} inputs, {WORKFLOW_NODES.length} workflows, {EDGES.length} connections. Click anything to see what it touches.
        </>
      }
    >
      <Wiring live={live} />
    </Shell>
  );
}
