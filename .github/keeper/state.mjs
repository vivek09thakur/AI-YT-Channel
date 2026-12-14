// The Keeper's view of the day: reads today's state from GitHub and prints it, and with --start begins any workflow
// that is due right now, with exactly the dashboard's /api/trigger logic (same WORKFLOWS and decide() code, imported
// from dashboard/src/lib). Run by .github/workflows/keeper.yml before the agent, and by hand:
//   node --no-warnings .github/keeper/state.mjs                 report
//   node --no-warnings .github/keeper/state.mjs --start         also start what is due (backup for Vercel's scheduler)
//   node --no-warnings .github/keeper/state.mjs --json          machine-readable report on the last line
// Needs Node 22.6+ (TypeScript imports are type-stripped) and GH_TOKEN or GITHUB_TOKEN with Actions read (write for --start).
// The repository comes from --repo, GITHUB_REPOSITORY or the default below. With --snapshot <file> the report ends with
// SAME or CHANGED against the previous run, for callers that poll.
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { WORKFLOWS } from "../../dashboard/src/lib/model.ts";
import { decide } from "../../dashboard/src/lib/trigger.ts";

const args = process.argv.slice(2);
const flag = (name) => args.includes(name);
const opt = (name, fallback) => {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const REPO = opt("--repo", process.env.GITHUB_REPOSITORY || "vivek09thakur/AI-YT-Channel");
const start = flag("--start");
const asJson = flag("--json");
const snapFile = opt("--snapshot", null);
const NOOP_MAX_SEC = 120; // a successful run shorter than this did no work: its guard job found nothing due (dashboard: state.ts)
const TOKEN_WARN_DAYS = 21;

const TOKEN = (process.env.GH_TOKEN || process.env.GITHUB_TOKEN || "").trim();
if (!TOKEN) {
  console.error("GH_TOKEN or GITHUB_TOKEN is required");
  process.exit(2);
}

let tokenExpiry = null;
async function gh(path, { method = "GET", body, raw = false } = {}) {
  const r = await fetch(`https://api.github.com/repos/${REPO}${path}`, {
    method,
    body,
    headers: {
      authorization: `Bearer ${TOKEN}`,
      accept: raw ? "application/vnd.github.raw+json" : "application/vnd.github+json",
      "x-github-api-version": "2022-11-28",
      "user-agent": "ai-yt-keeper",
      ...(body ? { "content-type": "application/json" } : {}),
    },
    signal: AbortSignal.timeout(30_000),
  });
  const exp = r.headers.get("github-authentication-token-expiration");
  if (exp) tokenExpiry = exp;
  if (r.status === 404 && raw) return null;
  if (!r.ok) throw new Error(`GitHub ${r.status} ${method} ${path}: ${(await r.text()).slice(0, 200)}`);
  if (r.status === 204) return null;
  return raw ? r.text() : r.json();
}

const now = new Date();
const today = now.toISOString().slice(0, 10);
const istDate = new Date(now.getTime() + 330 * 60_000);
const ist = `${String(istDate.getUTCHours()).padStart(2, "0")}:${String(istDate.getUTCMinutes()).padStart(2, "0")}`;
const clock = (hhmm) => {
  const [h, m] = hhmm.split(":").map(Number);
  return `${h % 12 || 12}:${String(m).padStart(2, "0")} ${h < 12 ? "am" : "pm"}`;
};
const clockISO = (iso) => clock(new Date(new Date(iso).getTime() + 330 * 60_000).toISOString().slice(11, 16));
const minAgo = (iso) => Math.max(0, Math.round((now.getTime() - new Date(iso).getTime()) / 60_000));

console.log(`Keeper ${clock(ist)} IST, ${today}${start ? "" : " (report only)"}`);

// 1. Each workflow: what is due, start it when the trigger logic says so.
const decisions = [];
const started = [];
for (const def of WORKFLOWS) {
  if (def.pausedUntilAccount) {
    decisions.push({ id: def.id, action: "paused", reason: `no upload account for group ${def.group}` });
    console.log(`${def.id.padEnd(10)} paused    ${decisions.at(-1).reason}`);
    continue;
  }
  const [text, runsData] = await Promise.all([
    gh(`/contents/${def.index}?ref=videos`, { raw: true }),
    gh(`/actions/workflows/${def.file}/runs?per_page=10&exclude_pull_requests=true`),
  ]);
  let entries = [];
  try { entries = text ? JSON.parse(text) : []; } catch { entries = []; }
  const runs = runsData.workflow_runs;
  const active = runs.find((r) => r.status !== "completed");
  const latest = runs[0];
  const d = decide(def, {
    nowIST: ist,
    publishedToday: Array.isArray(entries) ? entries.filter((e) => e && e.date === today).length : 0,
    activeRunUrl: active?.html_url,
    lastRunStartedMinAgo: latest ? minAgo(latest.created_at) : undefined,
    uploadAccount: true,
  });
  let note = "";
  if (d.action === "dispatch" && start) {
    await gh(`/actions/workflows/${def.file}/dispatches`, { method: "POST", body: JSON.stringify({ ref: "main", inputs: { auto: "true" } }) });
    started.push(def.id);
    note = "  -> STARTED";
  }
  decisions.push({ id: def.id, name: def.name, published: d.published, target: d.target, action: d.action, reason: d.reason, window: def.windowsIST });
  console.log(`${def.id.padEnd(10)} ${d.action.padEnd(9)} ${d.published}/${d.target}  ${d.reason}${note}`);
}

// 2. Today's runs across every workflow: posted videos, failures, running, checks (guard found nothing due).
const all = (await gh(`/actions/runs?created=>=${today}&per_page=100&exclude_pull_requests=true`)).workflow_runs;
const ours = all.filter((r) => /^(Generate|Maintain|Upload) /.test(r.name));
const dur = (r) => (new Date(r.updated_at).getTime() - new Date(r.created_at).getTime()) / 1000;
const failed = ours.filter((r) => r.conclusion === "failure" || r.conclusion === "timed_out");
const running = ours.filter((r) => r.status !== "completed");
const real = ours.filter((r) => r.conclusion === "success" && dur(r) >= NOOP_MAX_SEC);
const checks = ours.filter((r) => r.conclusion === "success" && dur(r) < NOOP_MAX_SEC);
const cancelled = ours.filter((r) => r.conclusion === "cancelled");
const posted = decisions.reduce((n, d) => n + (d.published ?? 0), 0);
const dayTarget = WORKFLOWS.filter((w) => !w.pausedUntilAccount).reduce((n, w) => n + w.target, 0);

console.log(`Today: ${posted} of ${dayTarget} videos posted; runs: ${real.length} real, ${checks.length} checks, ${failed.length} failed, ${cancelled.length} cancelled, ${running.length} running`);
for (const r of running) console.log(`  running: ${r.name} (${r.event}, started ${clockISO(r.created_at)}) ${r.html_url}`);
for (const r of failed) console.log(`  FAILED: ${r.name} (${r.event}, ${clockISO(r.created_at)}, ${Math.round(dur(r) / 60)} min) run ${r.id} ${r.html_url}`);
for (const r of cancelled) console.log(`  cancelled: ${r.name} (${r.event}, ${clockISO(r.created_at)}) run ${r.id}`);
const dispatched = ours.filter((r) => r.event === "workflow_dispatch").length;
const scheduled = ours.filter((r) => r.event === "schedule").length;
console.log(`Triggers today: ${scheduled} by GitHub cron, ${dispatched} by dispatch (Vercel /api/trigger, Keeper or manual)`);

// 3. Open failure issues (one per workflow, kept by .github/actions/report-failure) so the agent comments there.
const issues = await gh(`/issues?state=open&labels=pipeline-failure&per_page=20`);
for (const i of issues) console.log(`  open issue #${i.number}: ${i.title} ${i.html_url}`);

// 4. The token this ran with.
let tokenDays = null;
if (tokenExpiry) {
  tokenDays = Math.floor((new Date(tokenExpiry).getTime() - now.getTime()) / 86_400_000);
  console.log(`Token: expires ${tokenExpiry.slice(0, 10)} (${tokenDays} days)${tokenDays < TOKEN_WARN_DAYS ? "  <- RENEW SOON" : ""}`);
} else {
  console.log("Token: no expiry reported");
}

// 5. Snapshot diff so a quiet poll is obvious.
const snap = {
  date: today,
  published: Object.fromEntries(decisions.filter((d) => d.published !== undefined).map((d) => [d.id, d.published])),
  failed: failed.map((r) => r.id).sort(),
  running: running.map((r) => r.id).sort(),
};
if (snapFile) {
  let prev = null;
  if (existsSync(snapFile)) { try { prev = JSON.parse(readFileSync(snapFile, "utf8")); } catch { prev = null; } }
  const same = prev && JSON.stringify(prev) === JSON.stringify(snap) && started.length === 0;
  console.log(same ? "SAME as last tick" : `CHANGED since last tick${started.length ? ` (started: ${started.join(", ")})` : ""}`);
  writeFileSync(snapFile, JSON.stringify(snap));
}

if (asJson) {
  console.log(JSON.stringify({
    time: ist, date: today, posted, dayTarget, started, decisions,
    failed: failed.map((r) => ({ id: r.id, name: r.name, event: r.event, url: r.html_url, minutes: Math.round(dur(r) / 60) })),
    running: running.map((r) => ({ id: r.id, name: r.name, url: r.html_url })),
    cancelled: cancelled.map((r) => ({ id: r.id, name: r.name })),
    checks: checks.length, real: real.length, scheduled, dispatched,
    issues: issues.map((i) => ({ number: i.number, title: i.title, url: i.html_url })),
    tokenExpiry, tokenDays,
  }));
}
