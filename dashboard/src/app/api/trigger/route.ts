import { NextResponse, type NextRequest } from "next/server";
import { createHash, timingSafeEqual } from "node:crypto";
import { WORKFLOWS } from "@/lib/model";
import { decide, type Decision } from "@/lib/trigger";
import { effectiveTimes, reopened } from "@/lib/slots";
import { dispatchWorkflow, enableWorkflow, getWorkflow, listRuns, listSecrets, listVariables, readIndex, readRetry, readSlots, GitHubError } from "@/lib/github";
import { accountsFromSecrets, hasUploadAccount, nowIST, parseMapping, todayUTC, type AccountInfo } from "@/lib/state";
import { ConfigError, env } from "@/lib/env";
import { fmtClock } from "@/lib/time";

// External trigger for the daily workflows, for when GitHub's own cron does not create scheduled runs.
// Vercel's scheduler (the "schedules" entry in vercel.json) calls GET /api/trigger every 15 minutes from 6 am to
// 9 pm IST with "Authorization: Bearer <CRON_SECRET>"; any other scheduler can do the same with TRIGGER_SECRET. The
// route works out which workflow is due right now - from the due times in force today, lib/slots.ts: the configured
// ones or the ones the Maintain workflow's slot tuning chose, each followed by a retry window of up to 2.5 hours - and
// starts it with workflow_dispatch and auto=true, so the workflow's
// guard job applies exactly as it does for a scheduled slot. Two things keep it working with nobody watching:
// GitHub switches scheduled workflows off after 60 days without a commit and a switched-off workflow refuses
// dispatches too, so the route turns such a workflow back on before starting it (one switched off by hand stays
// off); and a run that has sat queued or in progress for 3 hours is stuck on GitHub's side (no job runs that long)
// and no longer blocks a new one.
// Each workflow is looked at on its own: when GitHub refuses a read or a dispatch for one of them, that one is
// reported with its error and the others are still started. Until 22 Dec 2026 the first error ended the call, so
// one workflow GitHub could not answer for kept every workflow after it in the list from running for that tick.
// A window that has closed opens once more when notes/retry.json says that what stopped the earlier tries has ended
// today (lib/slots.ts reopened: NotebookLM's five-hour allowance coming back); the guard job reads the same note.
//   Authorization: Bearer <secret>   (or header x-trigger-key, or ?key=)
//   ?dry=1          report what would be started, start nothing
//   ?workflow=nlm   only this workflow (nlm | story | stickman | fact | mythology)

export const maxDuration = 30;

/** A queued / in-progress run older than this is treated as stuck (the longest generate job times out at 120 min). */
const STALE_RUN_MIN = 180;

type Result = Decision & { dry: boolean; reenabled?: boolean; due: string[]; tuned: boolean; error?: string };

function describe(e: unknown) {
  if (e instanceof GitHubError) return `GitHub: ${e.message} (${e.path})`;
  return e instanceof Error ? e.message : String(e);
}

function authorized(req: NextRequest, expected: string[]) {
  const header = req.headers.get("authorization");
  const given = (header ? header.replace(/^Bearer\s+/i, "") : null) ?? req.headers.get("x-trigger-key") ?? req.nextUrl.searchParams.get("key") ?? "";
  const a = createHash("sha256").update(given).digest();
  return expected.some((s) => timingSafeEqual(a, createHash("sha256").update(s).digest()));
}

function minutesSince(iso: string, now: number) {
  return Math.max(0, Math.round((now - new Date(iso).getTime()) / 60_000));
}

async function handle(req: NextRequest) {
  const secrets = env.triggerSecrets();
  if (secrets.length === 0) return NextResponse.json({ error: "CRON_SECRET (or TRIGGER_SECRET) is not set on the server" }, { status: 503 });
  if (!authorized(req, secrets)) return NextResponse.json({ error: "wrong or missing key" }, { status: 401 });

  const dry = req.nextUrl.searchParams.get("dry") === "1";
  const only = req.nextUrl.searchParams.get("workflow");
  const now = new Date();
  const ist = nowIST(now);
  const today = todayUTC(now);
  const results: Result[] = [];

  try {
    // Only workflows flagged pausedUntilAccount need the account list; one secrets + variables read covers them all.
    // When that read fails, only those workflows are held back (they must not run without an account).
    let accounts: AccountInfo[] = [];
    let accountsError: string | null = null;
    if (WORKFLOWS.some((d) => d.pausedUntilAccount && (!only || d.id === only))) {
      try {
        const [secrets, variables] = await Promise.all([listSecrets(), listVariables()]);
        accounts = accountsFromSecrets(secrets, parseMapping(variables.find((v) => v.name === env.accountsVar())?.value));
      } catch (e) {
        if (e instanceof ConfigError) throw e;
        accountsError = describe(e);
      }
    }
    // The due times in force today; an unreadable file means the configured ones, as it does for the guard job.
    const slotsFile = await readSlots().catch(() => null);
    const retryNote = await readRetry().catch(() => null);
    for (const def of WORKFLOWS) {
      if (only && def.id !== only) continue;
      const times = effectiveTimes(def, slotsFile, now);
      const tag = { dry, due: times.due, tuned: times.tuned };
      const failed = (error: string): Result => ({
        workflow: def.id,
        file: def.file,
        action: "skip",
        reason: `not checked: ${error}`,
        published: 0,
        target: def.target,
        error,
        ...tag,
      });
      if (!def.trigger) {
        results.push({ ...decide(def, times, { nowIST: ist, publishedToday: 0 }), ...tag });
        continue;
      }
      if (def.pausedUntilAccount && accountsError) {
        results.push(failed(`the upload accounts could not be read (${accountsError})`));
        continue;
      }
      const uploadAccount = !def.pausedUntilAccount || hasUploadAccount(accounts, def);
      if (!uploadAccount) {
        results.push({ ...decide(def, times, { nowIST: ist, publishedToday: 0, uploadAccount }), ...tag });
        continue;
      }
      try {
        const [entries, runs] = await Promise.all([readIndex(def.index), listRuns(def.file, 10)]);
        const active = runs.find((r) => r.status !== "completed" && minutesSince(r.created_at, now.getTime()) < STALE_RUN_MIN);
        const latest = runs[0];
        const again = reopened(retryNote, def.id, now);
        const d: Result = {
          ...decide(def, again ? { ...times, windows: [...times.windows, again] } : times, {
            nowIST: ist,
            publishedToday: entries.filter((e) => e.date === today).length,
            activeRunUrl: active?.html_url,
            lastRunStartedMinAgo: latest ? minutesSince(latest.created_at, now.getTime()) : undefined,
            uploadAccount,
          }),
          ...tag,
        };
        if (d.action === "dispatch") {
          const wf = await getWorkflow(def.file);
          if (wf.state === "disabled_manually") {
            d.action = "skip";
            d.reason = "switched off on GitHub by hand (Actions > the workflow > Enable workflow)";
          } else if (wf.state !== "active") {
            d.reenabled = true;
            if (!dry) await enableWorkflow(def.file);
          }
        }
        if (d.action === "dispatch" && !dry) {
          await dispatchWorkflow(def.file, { auto: "true" });
        }
        results.push(d);
      } catch (e) {
        if (e instanceof ConfigError) throw e;
        results.push(failed(describe(e)));
      }
    }
  } catch (e) {
    if (e instanceof ConfigError) return NextResponse.json({ error: e.message, results }, { status: 503 });
    throw e;
  }

  // Every workflow that was to be checked failed: the caller gets an error status, as it did when the first error ended the call.
  const errors = results.filter((r) => r.error).map((r) => ({ workflow: r.workflow, error: r.error }));
  const checked = results.filter((r) => WORKFLOWS.find((d) => d.id === r.workflow)?.trigger);
  if (errors.length > 0 && errors.length === checked.length) {
    return NextResponse.json({ error: errors.map((e) => `${e.workflow}: ${e.error}`).join("; "), results }, { status: 502 });
  }

  return NextResponse.json({
    time: `${fmtClock(ist)} IST`,
    date: today,
    started: results.filter((r) => r.action === "dispatch").map((r) => r.workflow),
    ...(errors.length > 0 ? { errors } : {}),
    results,
  });
}

export const GET = handle;
export const POST = handle;
