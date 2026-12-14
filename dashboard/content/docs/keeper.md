# Keeper

The **Keeper - Fix failures, review the day** workflow is the part of the project that looks after the other parts. It exists so that the videos keep coming when nobody opens the Actions tab for months: no PC, no local clone, no person watching. It is GitHub Copilot CLI running headless on an Actions runner with one fixed set of instructions, `.github/keeper/prompt.md`, and one script that tells it the state of the day, `.github/keeper/state.mjs`. It talks only to GitHub: the run logs, the issues and the repository.

## What it does

**After a failure.** Every daily workflow (the five generators, the upload, the maintenance run, the dashboard deploy) triggers the Keeper when a run ends in failure. The Keeper reads the failed log, finds the first real error and decides which of five things it was:

| Verdict | Examples | What the Keeper does |
|---|---|---|
| transient | runner trouble, meta.ai slow or blocking the runner, tmpfiles.org down, a push race, YouTube 5xx | one comment on the workflow's `pipeline-failure` issue saying nothing needs doing; the retry slots and the dashboard's trigger run it again |
| credential | Meta AI cookies rejected, YouTube `invalid_grant`, Instagram code 190, NotebookLM auth failed, Vercel 403 | a comment with the exact secret names to renew and a link to the handbook section, plus one line in the `Keeper: a person is needed` issue; later failures of that workflow are skipped for the day |
| quota | NotebookLM daily limit, YouTube `quotaExceeded`, Actions minutes, an LLM key out of credit | a comment; nothing to fix |
| expected stop | `stop_run.py` cancelled the run on purpose | says so, stops |
| bug | a traceback, a changed API, a broken workflow expression, a dependency that vanished, a site that changed its markup | fixes it in the smallest change, verifies (type check, lint, build, `py_compile`, YAML parse), commits with a trailer, and the workflow pushes it to `main`; comments the diagnosis and the commit subject on the issue |

Every comment starts with `Keeper (<verdict>):`, so you can filter your notification emails on it. The `pipeline-failure` issue of a workflow is the one `.github/actions/report-failure` already keeps (title `[<workflow>] daily run is failing`, closed on the next success), so the Keeper's verdict arrives in the same thread as the failure itself.

**Every night at 9:35 pm IST** (cron `5 16 * * *` UTC) it looks at the whole day from `state.txt`: for each workflow whose posted count is below its target it finds out why if nothing from it already covers it, notes workflows that were due and never ran two days in a row, and checks when its own token expires. Everything only a person can do goes into one issue, `Keeper: a person is needed` (label `keeper`), one line each, newest first. If everything posted and nothing failed it writes nothing.

**By hand** (Actions > Keeper > Run workflow): empty `run_id` is a review of the day; a run id makes it look at that run as if it had just failed.

## What it may change, and what it may not

The agent commits but never pushes. The step after it, "Check and push", is a fence written in plain shell that the agent cannot edit in the same run:

- discards anything not committed (an uncommitted edit is not a fix);
- refuses the push, resets to `origin/main` and opens or updates the issue `Keeper: change blocked` when the commits touch `.github/keeper/**`, `.github/workflows/keeper.yml` or `.github/actions/report-failure/**`, change more than 12 files, or add a line that looks like a token or a private key;
- otherwise pushes to `main` with `KEEPER_TOKEN`, so a dashboard fix still triggers **Deploy dashboard** the way a person's push would.

The instructions also forbid, and the nightly review checks for: changing schedules, due times, `DAILY_TARGET`, `DUE_UTC`, upload groups or account mappings; deleting from the `videos` branch; re-running failed runs; opening pull requests; touching repository secrets or variables; more than one fix per run; and fixing the same workflow for the same cause more than three days in a row (after that it hands over to the person issue with what it tried).

Two more brakes live in the workflow itself: it never runs more than 12 times a day (a fix that broke the deploy would otherwise call it again and again), and once it has ruled credential or quota on a workflow today, later failures of that workflow are skipped until the nightly review.

## The one secret it needs

`KEEPER_TOKEN` is a fine-grained personal access token of the repository owner (a classic `ghp_` token does not work for Copilot). The workflow itself only has read access; this token does the work.

Create it at GitHub > Settings > Developer settings > Personal access tokens > Fine-grained tokens:

- Repository access: only this repository
- Repository permissions: Actions, Contents, Issues, Pull requests, Workflows = Read and write; Metadata = Read
- Account permissions: Copilot Requests = Read
- Expiration: the longest offered

Add it as a repository secret named `KEEPER_TOKEN`. Each Keeper run costs Copilot premium requests on the owner's plan; a day with no failures costs one request for the nightly review, a day with a bug to fix costs a few dozen.

The token expires. `state.txt` carries a `Token:` line with the days left, the run shows a warning under 21 days, and the nightly review puts "the Keeper's token expires on <date>" into the person issue. Renewing it is the one thing the Keeper cannot do for itself: make a new token with the same permissions and replace the secret.

Workflows pushes are the reason for the Workflows permission: a fix inside `.github/workflows/*.yml` (other than the Keeper's own) is rejected by GitHub without it.

## Variables

| Name | Default | What |
|---|---|---|
| `KEEPER_PAUSED` | unset | `1` switches the Keeper off (the job is skipped; the failure issues keep working as before) |
| `KEEPER_MODEL` | `claude-fable-5.1` | the model Copilot CLI uses; any model the owner's plan offers |

## Reading a run

The run summary has three parts: the agent's answer (four lines: Event, Cause, Did, Needs a person), the push result (`none`, a short commit sha, or `blocked`) and the state the Keeper saw before it started. The full transcript is the `keeper-log` artifact, kept 14 days. On the Board, a Keeper commit looks like any other push by `github-actions[bot]`.

## What still needs a person

The Keeper keeps the machine running; it cannot replace the accounts behind it. These end up in `Keeper: a person is needed` and nowhere else:

- Meta AI cookies (`META_AI_DATR`, `META_AI_ECTO_1_SESS`): a browser session that Meta rotates; when it dies the fact and mythology videos and the Meta AI notes stop until someone logs in again and updates the secrets ([Fact video](/docs/fact)).
- YouTube refresh tokens (`YT_USERn_REFRESH_TOKEN`): seven-day life while the OAuth consent screen is in Testing ([Overview](/docs#upload-accounts)).
- NotebookLM (`NOTEBOOKLM_MASTER_TOKEN_JSON`): no fixed expiry, but the throwaway account can be suspended ([NotebookLM short](/docs/notebooklm)).
- `KEEPER_TOKEN` itself, and the dashboard's `GITHUB_TOKEN` on Vercel, when they expire.

## Errors

| In the run | Means | Do |
|---|---|---|
| `secret KEEPER_TOKEN is not set` | the first step found no token | create the token above and add the secret |
| `copilot: command not found` or a non-zero install | `npm install -g @github/copilot` failed on the runner | usually transient; the next trigger installs again |
| `Keeper commit blocked: ...` | the fence refused the commit (details in `Keeper: change blocked`) | read the issue; if the change was right, make it by hand |
| `could not push to main after 3 tries` | three pushes raced with other pushes to `main` | nothing; the next failure or the nightly review commits again on top of the new `main` |
| `the Keeper already ran 12 times today` | the daily cap | look at the day's Keeper runs: something is failing in a loop |
| `401` or `Copilot Requests` in `keeper.log` | the token lacks the Copilot Requests permission or the plan has no requests left | regenerate the token with that permission, or wait for the plan's reset |
