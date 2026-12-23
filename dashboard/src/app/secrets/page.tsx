import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { Suspense } from "react";
import { Loading } from "@/components/Loading";
import { Problem } from "@/components/Problem";
import { Shell } from "@/components/Shell";
import { Wiring } from "@/components/Wiring";
import { getSession } from "@/lib/auth";
import { loadWiringLive } from "@/lib/state";
import { inputTally } from "@/lib/wiring";

export const metadata: Metadata = { title: "Secrets" };

export default function Page() {
  return (
    <Suspense fallback={<Loading current="secrets" shape="board">Reading secret names from GitHub</Loading>}>
      <SecretsPage />
    </Suspense>
  );
}

// The same wiring map as /wiring, opened on the inputs: every secret and variable as a chip, each one leading to the
// workflows that read it. The side panel shows what GitHub holds for a chip, with the last change and a variable's value.
async function SecretsPage() {
  const session = await getSession();
  if (!session) redirect("/login");
  let live;
  try {
    live = await loadWiringLive();
  } catch (e) {
    return (
      <Shell current="secrets" user={session.user}>
        <Problem error={e} />
      </Shell>
    );
  }
  const tally = inputTally(
    live.secrets.map((s) => s.name),
    live.variables.map((v) => v.name),
  );
  const accounts = live.accounts.length;
  return (
    <Shell
      current="secrets"
      user={session.user}
      tone={tally.missing ? "bad" : "ok"}
      summary={
        <>
          {tally.set} of {tally.total} inputs set{tally.missing ? `, ${tally.missing} missing` : ""}, {accounts} upload account{accounts === 1 ? "" : "s"}. Click a chip to see what reads it and when it last changed.
        </>
      }
    >
      <Wiring live={live} lens="inputs" />
    </Shell>
  );
}
