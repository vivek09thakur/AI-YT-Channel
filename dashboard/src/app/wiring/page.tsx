import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { Suspense } from "react";
import { Loading } from "@/components/Loading";
import { Problem } from "@/components/Problem";
import { TopBar } from "@/components/TopBar";
import { Wiring } from "@/components/Wiring";
import { getSession } from "@/lib/auth";
import { env } from "@/lib/env";
import { listSecrets, listVariables } from "@/lib/github";
import { accountsFromSecrets, parseMapping } from "@/lib/state";
import { EDGES, INPUTS, WORKFLOW_NODES } from "@/lib/wiring";

export const metadata: Metadata = { title: "Wiring" };

export default function Page() {
  return (
    <Suspense fallback={<Loading>Reading secret names from GitHub</Loading>}>
      <WiringPage />
    </Suspense>
  );
}

async function WiringPage() {
  const session = await getSession();
  if (!session) redirect("/login");
  let secrets, variables;
  try {
    [secrets, variables] = await Promise.all([listSecrets(), listVariables()]);
  } catch (e) {
    return (
      <>
        <TopBar session={session} current="wiring" />
        <Problem error={e} />
      </>
    );
  }
  const mapping = parseMapping(variables.find((v) => v.name === env.accountsVar())?.value);
  const accounts = accountsFromSecrets(secrets, mapping);
  const live = { repo: env.repo(), secrets: secrets.map((s) => s.name), variables: variables.map((v) => v.name), accounts };
  return (
    <div className="h-dvh flex flex-col">
      <TopBar
        session={session}
        current="wiring"
        summary={
          <>
            {INPUTS.length} inputs, {WORKFLOW_NODES.length} workflows, {EDGES.length} connections. Click anything to see what it touches.
          </>
        }
      />
      <Wiring live={live} />
    </div>
  );
}
