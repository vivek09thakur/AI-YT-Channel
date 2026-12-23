# Dashboard

A small read-only web app that shows the pipeline as a board: the generation workflows on the left and the YouTube and Instagram accounts they post to on the right, plus an Insights page that charts the week and each channel's numbers, a Runs page with today's videos and recent runs, and a Wiring page that draws how every secret and variable, workflow, output and channel connect (the Secrets page is the same map opened on the inputs). Nothing can be changed from here; secrets, variables and runs are managed on GitHub. The one thing it does besides reading is the `/api/trigger` endpoint, which starts the day's workflows when an outside scheduler asks it to (see [External trigger](#external-trigger)).

The app is the `dashboard/` folder of the pipeline repo on `main`. It runs on Vercel (or locally) and talks to GitHub with a fine-grained personal access token. Nothing is stored in the app itself: secrets live in the repo's Actions secrets, display names and workflow groups live in one repo variable (`DASHBOARD_ACCOUNTS`), and "posted today" comes from the `videos` branch indexes plus the Actions run history.

## What you see

| Page | Meaning |
| --- | --- |
| Board | Workflow tiles on the left (title, posted-today count, next event), account tiles on the right with a green dot when every required secret is set and a red dot when one is missing; a YouTube account tile also says how far the channel is from the next Partner Program tier ("7 % to fan funding", from `notes/meter.json`, see [Monetization meter](/docs/feedback#monetization-meter)), and its panel has a bar per tier and the gates of the next one with the pace and the days to each. Between them a small pill per upload group (the `_FOR` value: `nlm`, `fact`, `story`, `mythology`, `stickman`): the workflows of a group run into the pill, the pill runs out to every account tagged for it, so each account is drawn once however many workflows post there. A red pill and line mean no account takes that group yet; an account tagged for every group sits in its own lane with a line from each pill. The five generation workflows are shown, titled as on GitHub without the "Generate - " prefix; the fact and mythology videos have one video a day (due 6:30 am and 8:30 am IST), so their tile shows a single window. The fact video has a lane of its own: its `fact` pill leads to the Instagram page tagged for it ("No Instagram account" and a red line until one is, and the tile says Paused). The mythology video sits in the story lane and has a second line to the `mythology` pill in the lane below, its YouTube channel; its Instagram line runs straight to the account instead of into the `story` pill, because that pill also leads to the story channel on YouTube, where it does not post. A tile's dot is green when done, blue while running, red when today's run failed or when the window passed with no run at all ("Missed 6:30 am video": GitHub never started any of its slots, start one by hand to catch up). Click a tile for details. |
| Insights | Charts, as cards that arrange themselves in columns. First the pipeline: the last 7 days as one bar split by stream with the count under each part, the same week day by day against the daily plan, and the recent runs of each workflow as two marks (succeeded and finished; the gap is what failed). Then the YouTube channels against the Partner Program, from `notes/meter.json`: subscribers now and what the next tier needs, and the Shorts views of the last 90 days. Then one section per channel that has audience notes (`notes/<group>.json`, see [Audience feedback](/docs/feedback)): the sentence the notes end on, median and best views by video length with the number of videos each length was measured on, the same two marks by kind of video and by genre, the five most watched videos and the topics lined up next. Point at a mark, or press it, to read its exact numbers. A card says so when its file is not there yet. |
| Runs | A sidebar lists Today and each workflow; a red dot marks a workflow that failed today, a blue one a workflow that is running. Today shows the publishing windows drawn across the day, one row per workflow: green when the video posted (the dot is the run that did it), red when every attempt failed, blue while a run is going, outlined when the window is still ahead, grey when it passed with no run. Below it a summary of the day (runs so far, next run, accounts ready, videos in the last 7 days), a "Needs a look" list when something is off, then one card per workflow. Each card is a log of today's videos, time first: the title (linking to the file) and where it went, with any failed upload named in red and linked to the job. If nothing posted yet the card says what happens next. The footer has a 7-day posting history and a one-line summary of recent runs (how many succeeded, how many failed, the typical length, and separately how many were checks: slots whose guard job found nothing due and did no work, shown as "Nothing due" in the list so they do not pass for successful runs); open it to see the last six runs with their duration and a link to the log. It is already open when the workflow failed today. Picking a workflow in the sidebar (or clicking its name in the schedule) shows just that workflow: its windows, today's videos and the run history already open. |
| Wiring | One graph of the whole project, left to right: every secret and variable grouped by family (LLM keys, NotebookLM, Meta AI session, voice, Actions budget, YouTube, Instagram, Vercel, the dashboard's own environment), the workflows that read them (the icon on a tile says what kind it is: a generator, Upload, upkeep, a check, a deploy), what each workflow writes (videos and indexes, audience notes and the analytics artifact, the failure issue, the Vercel deployment), the upload group pills (`nlm`, `fact`, `story`, `mythology`, `stickman`, the same junction the Board draws: Upload posts to a group, the group fans out to every account tagged for it, red when none is) and the channels that get the result, listed in group order, with the live state of each secret drawn on its chip (set / missing). A secret or variable that exists in the repo but that no workflow reads is drawn in its own "Not used by any workflow" group. Click a chip, a workflow, an output, a group pill or a channel: everything connected to it lights up (a pill passes the light through, so a channel shows the Upload workflow behind its group) and a side panel lists the connections by kind (read by, writes, calls, starts, posts to, read back by, measured by) with links to the GitHub secret settings, the workflow file, its runs, the `videos` branch and the "where to get it" page; for a chip or a channel the panel also lists what is stored on GitHub under those names, when each was last changed and, for variables, the value (secret values are never shown; GitHub does not return them). The panel is optional: its X (which stays at the top while the list scrolls) hides it and leaves the wiring lit, later picks then only light the wiring, and "Show details" brings it back; the browser remembers the choice. Esc, a second click on the same tile or a click on the empty canvas clears the pick. "Show the feedback loop" lights the cycle Meta AI → Maintain (notes) → notes → generators → Upload → groups → channels → Maintain. The graph itself is static (`src/lib/wiring.ts`), only the secret states, the dates and the channel list are live, so edit that file when a workflow gains or loses a secret. |
| Secrets | The same map, opened on the inputs: the view starts fitted to the secret and variable groups and the workflows, and the top bar counts how many of the inputs are set and how many upload accounts exist. Open `/secrets#NAME` to land on one chip. |
| Docs | These pages, rendered from `content/docs/*.md`. Open to anyone with the link, no sign-in; the other pages still need one, and a visitor who is not signed in sees only the Docs icon and Sign in in the sidebar. |

**Colours.** Each stream of videos keeps one colour on every page. In dark mode they are the bright marks GWUA's dashboard uses: `nlm` cyan, `fact` lime, `story` amber, `mythology` violet, `stickman` blue. In light mode: peacock teal, pink, saffron, indigo and turmeric yellow. On the Board it is the glyph at the head of the workflow tile, the squares that count today's videos (one per video due, filled once it is posted), the pill, the lines and the account tiles. On the Wiring page it marks the stream's generator, its files on the `videos` branch, its pill and its channels, and the lines of the stream's own circuit: what the generator reads and writes, what it reads back (dashed), its call to Upload and the group it is posted through. The lines between the other workflows keep the colours of the legend. On Runs it is the mark in front of a workflow's name, on Insights the part of a bar or the line that belongs to the stream. Green and red are kept for states (done, failed or missing); running is drawn as a ring, and a missing link is dashed as well as red, so neither is taken for a stream.

**The frame** is the same as GWUA's dashboard, and so are the colours of dark mode and the logo. The pages are down the left as icons under the logo (rest the pointer on one for its name), always there, also on a phone; at the bottom of that bar are the sun or moon button, which switches between light and dark mode (the choice is kept in the browser, and until you pick one the system setting is followed), and Sign out. The bar on top names the page and says in one line how things stand; on the Board and Runs pages a dot leads the line, green when all is well, blue while a run is going, red when a run failed or a video was missed today. The two maps have zoom buttons in a corner (out, fit, in). Scrollbars are hidden; the wheel, touch and the keys still scroll. The Board and Runs pages refresh themselves every minute, and a page that is still waiting for GitHub shows the frame with grey shapes where its content will be.

Every page is built on the server from GitHub's answers, and that round trip is what you wait for, not the drawing. Reads are kept for 15 seconds, and for up to two minutes a page is served from the last answer while a fresh one is fetched behind it, so moving between pages and the minute refresh are quick; the first visit after a quiet spell is the slow one (a few seconds for the Board and Runs pages, which read every workflow's index and run history). Starting a run through `/api/trigger` clears the cache.

## Environment variables

Copy `.env.example` to `.env.local` for local use, or set the same names in the Vercel project.

| Name | Required | What it is |
| --- | --- | --- |
| `GITHUB_REPO` | yes | `owner/name` of the repo that holds the workflows, e.g. `vivek09thakur/AI-YT-Channel`. |
| `GITHUB_TOKEN` | yes | Fine-grained personal access token, see below. |
| `AUTH_SECRET` | yes | Long random string that signs the login cookie. `openssl rand -hex 32` or `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`. |
| `GOOGLE_CLIENT_ID` | yes | The client ID of the Google OAuth client people sign in through, see [Sign-in](#sign-in). |
| `GOOGLE_CLIENT_SECRET` | yes | The client secret of the same OAuth client. |
| `GOOGLE_USERS` | yes | Who can sign in: their Google addresses, separated by commas. |
| `CRON_SECRET` | for the trigger | Long random string (16+ characters). Vercel's scheduler sends it when it calls `/api/trigger`; the route checks it. Unset = the route answers 503 and starts nothing. |
| `TRIGGER_SECRET` | no | Second key for `/api/trigger`, for another scheduler or a browser test. Same format. |
| `VIDEOS_BRANCH` | no | Branch that holds the published indexes. Default `videos`. |
| `WORKFLOWS_BRANCH` | no | Branch the trigger starts the workflows on. Default `main`. |
| `ACCOUNTS_VARIABLE` | no | Repo variable that stores names and groups. Default `DASHBOARD_ACCOUNTS`. |

### GitHub token

GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token
(<https://github.com/settings/personal-access-tokens/new>, logged in as the repo owner).

- Repository access: only the pipeline repo.
- Repository permissions:
  - Actions: read and write (runs and jobs; write is what lets `/api/trigger` start a run. Read is enough if you do not use the trigger)
  - Secrets: read (names and update dates only)
  - Variables: read (`DASHBOARD_ACCOUNTS`)
  - Contents: read (indexes on the `videos` branch)
  - Issues: read (open `pipeline-failure` issues)
  - Metadata: read (added automatically)

### Sign-in

People sign in with a Google account; there are no names and passwords. The sign-in page has one button. It sends the browser to Google, Google says which address is asking, and the dashboard lets it in when that address is in `GOOGLE_USERS`. Everyone who signs in sees the same read-only pages.

```
GOOGLE_USERS=you@gmail.com, friend@gmail.com
```

Commas, spaces and new lines all separate the addresses; capitals do not matter. The dashboard asks Google for the address only (`openid email`), reads nothing from the account and keeps no Google token.

The OAuth client is made once, in the Google Cloud console of any Google account:

1. Open <https://console.cloud.google.com/auth/overview> (pick or create a project) and fill in the consent screen: app name, your address as the support and contact address, audience **External**.
2. **Clients** → **Create client** → application type **Web application**. Under **Authorised redirect URIs** add the dashboard's address followed by `/api/auth/google/callback`, letter for letter, for example `https://your-dashboard.vercel.app/api/auth/google/callback`. Add `http://localhost:3000/api/auth/google/callback` as well if you run the dashboard on your PC.
3. Copy the client ID and the client secret into `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.
4. **Audience**: while the publishing status is **Testing**, Google only lets in the addresses listed there as test users, so add the same addresses as in `GOOGLE_USERS`, or press **Publish app** (asking for nothing but the address needs no review by Google).

On Vercel the address Google sends people back to is always the project's production domain, whichever deployment was opened, so one redirect URI is enough.

Sessions last 30 days and are stored in an httpOnly cookie. Taking an address out of `GOOGLE_USERS` signs it out on its next request (on Vercel, after the redeploy that picks up the change); changing `AUTH_SECRET` signs everyone out. When the sign-in comes back with a message: "not on this dashboard's list" means Google vouched for an address that is not in `GOOGLE_USERS`; "did not finish" usually means the redirect URI on the OAuth client does not match the dashboard's address.

## Run locally

Node 20 or newer.

```
cd dashboard
npm install
cp .env.example .env.local   # then fill it in
npm run dev
```

Open <http://localhost:3000>. `npm run lint` and `npm run build` must pass before committing.

`npm run dev` compiles each page on first visit and ships unminified code, so it feels slower than the deployed site. To see the dashboard at its real speed locally, build it and start the production server instead:

```
npm run build
npm start
```

## Deploy on Vercel

The app lives in `dashboard/` on `main`, next to the pipeline. `vercel.json` pins the Next.js preset and the Mumbai region (`bom1`, change if you are elsewhere) and declares the schedule that calls `/api/trigger`.

Vercel's Git integration is **not** connected to the repo. It would react to every push on every branch, and the workflows push to `main` (story and fact files) and to `videos` several times a day; each of those showed up as a failed or skipped deployment. Instead the **deploy** task of the **Maintain** workflow (`.github/workflows/maintain.yml`) uploads this folder with the Vercel CLI and lets Vercel build it. It runs when a push to `main` changes something under `dashboard/`, or by hand from Actions → Maintain → Run workflow with `task` = deploy. The root `.vercelignore` limits the upload to `dashboard/` (minus `node_modules`, `.next`, `.env*`).

One-time setup:

1. Vercel → Add New → Project → Create without a Git repository (or import the repo once, then Settings → Git → Disconnect). Framework preset: Next.js. Root Directory: `dashboard`.
2. Settings → Environment Variables: the six required ones above (and any optional ones, plus `CRON_SECRET` for the schedule), for Production.
3. `cd dashboard && npx vercel link` on your PC, pick the project. Copy `orgId` and `projectId` from the `.vercel/project.json` it writes into the `env` block of the `deploy` job in `maintain.yml` (they are ids, not secrets).
4. Vercel → Account settings → Tokens → Create, scoped to the team that owns the project. Add it to the repo as the `VERCEL_TOKEN` secret (Settings → Secrets and variables → Actions). The workflow stops with a clear error when it is missing.
5. Actions → Maintain → Run workflow with `task` = deploy. The run's summary shows the deployment URL; Vercel points the project domain at it.

Build errors show on Vercel (the CLI prints the inspect URL in the run log), so run `npm run lint` and `npm run build` before pushing. The free Hobby plan is enough; the app makes a handful of GitHub API calls per page load (well under the 5,000/hour token limit even with the one-minute refresh).

## External trigger

GitHub's cron can stop creating scheduled runs for a repo with no error anywhere (this repo had a day with zero scheduled runs across 55 slots). `/api/trigger` makes publishing independent of it. Vercel's own scheduler calls the route every 15 minutes from 6 am to 9 pm IST (the `schedules` entry in `vercel.json`, [Vercel Schedules](https://vercel.com/docs/schedules), free on Hobby, where a run can arrive up to 15 minutes after its slot). On each call the route reads the `videos` branch indexes and the run list, and for each workflow decides exactly what the guard job would decide for a cron slot:

- a workflow marked `pausedUntilAccount: true` in `src/lib/model.ts` is skipped (reason "paused until an upload account ... is configured") while no configured account for its group exists; the pause lifts on its own once one is added (an account with a `_FOR` secret counts once `DASHBOARD_ACCOUNTS` records that group for it; one whose group the dashboard does not know leaves the pause in place). The stickman reel and the fact video are marked this way; each has its Instagram page now (fact since 20 Dec, stickman since 23 Dec), so neither is paused. While a workflow is paused the board and Runs page show it as Paused, draw its windows in the faint outline and leave it out of the "N of M videos posted today" totals;
- every workflow marked `trigger: true` in `src/lib/model.ts` is started from here (all five today); one marked `false` would be listed with the reason "GitHub's cron only; not started from here";
- inside the workflow's hours only: from each due time for 2.5 hours, or until the next due time or 9 pm IST if that comes first. The configured due times (`dueIST` in `src/lib/model.ts`) are fact short 7:00 am / 9:00 am, story 7:30 am / 9:30 am, fact video 6:30 am, mythology video 8:30 am, stickman 8:00 am / 10:00 am IST; the [slot tuning](/docs/feedback#slot-tuning) can move them, so the route first reads `notes/slots.json` from the `videos` branch (while it is less than 4 days old) and uses the active due times from there (`src/lib/slots.ts`; the answer lists `due` and `tuned` per workflow);
- a window that has closed opens once more when `notes/retry.json` on the `videos` branch says that what stopped the earlier tries has ended today: NotebookLM's five-hour allowance coming back after the window had closed (2.5 hours from that moment, not past 9 pm IST; the guard job reads the same note);
- a run is started only while a video that is due by now is still missing (first due time, then the second; 2 a day, 1 for the Meta AI videos), never when a run of that workflow is queued or in progress, and not within 25 minutes of the previous run (the cron retried every 30). A run that has sat queued or in progress for more than 3 hours is treated as stuck and no longer blocks the next start (one such run once held a workflow for a week);
- if GitHub has switched the workflow off, the route switches it back on before starting it: GitHub disables every scheduled workflow after 60 days without a commit to the repo, and a disabled workflow also refuses `workflow_dispatch`. Only a workflow disabled by hand (Actions > the workflow > "Disable workflow") is left alone, with that reason in the answer (`reenabled: true` marks a result where this happened). This needs the token's **Actions: read and write**, which the dispatch needs anyway;
- the run is started with the `auto` input on, so the workflow's own guard job re-checks the index and still skips if a video appeared in the meantime. Started runs show as "manual" on the Runs page because GitHub records them as `workflow_dispatch`.

Request: `GET` or `POST https://<your-dashboard>/api/trigger` with header `Authorization: Bearer <CRON_SECRET or TRIGGER_SECRET>` (also accepted: header `x-trigger-key`, or `?key=`). Add `?dry=1` to see the decision without starting anything, and `?workflow=nlm|story|stickman|fact|mythology` to look at one workflow. The answer is JSON: `time`, `date`, `started` (list of workflow ids), and one `results` entry per workflow with `action`, `reason`, `published` and `target`. Wrong key: 401. No secret set: 503. Each workflow is checked on its own: when GitHub refuses a read or a dispatch for one, that one is listed under `errors` (and in its `results` entry) and the others are still started, with status 200; only when every workflow failed is the answer 502 with the messages.

Setup:

1. Vercel → Settings → Environment Variables → add `CRON_SECRET` (any random string, 16+ characters) for Production. Make sure the `GITHUB_TOKEN` there has **Actions: read and write**, and give it **no expiration** (a fine-grained token with an expiry date takes the trigger down with it on that day; GitHub removes a token only after a year of no use, and this one is used every 15 minutes).
2. Run the deploy task (Actions → Maintain → Run workflow, `task` = deploy), or Redeploy on Vercel. Vercel reads `CRON_SECRET` at build time and creates the schedule from `vercel.json`; it appears under the project's **Schedules** tab with its execution history, and can be paused or run now from there.
3. Test: open `https://<your-dashboard>/api/trigger?dry=1&key=<CRON_SECRET>` in a browser; the response says what would start and why not. Or press "Run now" on the schedule and look at the execution history.

Changing `CRON_SECRET` later needs a redeploy (Vercel sends the value the current deployment was built with). To use another scheduler as well or instead, for example [cron-job.org](https://cron-job.org) every 10 minutes 9 am to 10 pm `Asia/Kolkata`, set `TRIGGER_SECRET` and send it as `Authorization: Bearer <TRIGGER_SECRET>`; the route only starts a run when one is due, so two schedulers calling it do no harm.

Anyone with a secret can start runs (which spend Actions minutes and NotebookLM quota), nothing else.

## How accounts map to secrets

The pipeline reads numbered secrets (`YT_USER1_*`, `IG_USER1_*`, …) and the legacy single-account names (`YT_FOR`, `YT_REFRESH_TOKEN`, `IG_FOR`, `IG_USER_ID`, `IG_ACCESS_TOKEN`). The dashboard infers the account list from which secret names exist.

Because secret values cannot be read back, the display name, owner and the list of groups (`nlm`, `story`, `stickman`, `mythology`, `fact`) are kept in the `DASHBOARD_ACCOUNTS` repo variable as JSON, maintained by hand (GitHub → Settings → Secrets and variables → Actions → Variables, or `gh variable set DASHBOARD_ACCOUNTS`):

```json
{ "YT_USER1": { "name": "Main channel", "owner": "Vivek", "for": [], "privacy": "" },
  "IG_USER1": { "name": "Facts page", "for": ["nlm", "stickman"] } }
```

`for: []` means every workflow but the two opt-in groups (`mythology`, `fact`, which an account must name), matching how the pipeline treats an empty or `all` `_FOR` secret. Keep `for` in step with the account's `_FOR` secret; the workflows never read the variable. Only `upload-video.yml` (named `YT_*` / `IG_*` secrets passed to `pipeline/notebooklm/upload_accounts.py`) decides where a video goes. A key that exists only in the variable is shown as a planned account ("Planned, secrets to add") until its secrets are added. An account whose `for` is not recorded is drawn with red lines; once a run has posted there the dashboard uses the observed uploads instead.

Upload results come from the job names of each run (`Upload shorts / Upload youtube/user1`). Every workflow uploads one 9:16 Short per run, so a channel shows one chip per video; runs from before the landscape upload was dropped can still show a second chip marked "landscape".

## Files

| Path | What it does |
| --- | --- |
| `src/lib/model.ts` | Workflows, platforms, account fields and the secrets catalogue (mirrors the Overview tables). |
| `src/lib/github.ts` | GitHub REST calls: secrets, variables, indexes, runs, jobs, issues, and `dispatchWorkflow` for the trigger. Reads are cached in memory (15 s fresh, served stale for up to 2 min while refreshing); any write clears the cache. |
| `src/lib/state.ts` | Builds the overview: accounts from secret names, today's posts, per-account upload results, workflow state. Also `loadWiringLive`, the live part of the Wiring and Secrets pages. |
| `src/lib/trigger.ts`, `src/app/api/trigger/route.ts` | External trigger: the pure "is a run due now" decision, and the route that checks the secret, reads GitHub and starts the workflow. |
| `src/lib/wiring.ts`, `src/components/Wiring.tsx`, `src/components/wiringNodes.tsx`, `src/app/wiring/page.tsx`, `src/app/secrets/page.tsx` | The Wiring and Secrets pages: the static graph (inputs by family, workflows, outputs, edges) and the input tally, the React Flow canvas with the highlight logic and side panel, the node components, and the two routes that overlay the live secret states, dates, variable values and accounts (the Secrets route opens the map on the inputs). |
| `src/lib/google.ts`, `src/app/api/auth/google/` | Sign-in with Google: the route the button opens (it notes a state and a PKCE verifier in a ten-minute encrypted cookie and sends the browser to Google) and the callback route (it checks the state, trades the code for Google's answer, takes the verified address from it and sets the session cookie when the address is in `GOOGLE_USERS`). |
| `src/lib/session.ts`, `src/lib/auth.ts`, `src/proxy.ts` | The list of addresses and the signed session token; the cookie helpers; redirect to `/login`. |
| `src/app/actions.ts` | Server action: sign out. |
| `src/app/login/` | The sign-in page: the logo, one sentence, the Google button, and the reason when a sign-in came back without success. |
| `src/lib/notes.ts`, `src/components/Insights.tsx`, `src/components/charts.tsx`, `src/components/PointTip.tsx`, `src/app/insights/page.tsx` | The Insights page: the reader of `notes/<group>.json`, the cards, the chart kinds (bar split by share, line chart, two-mark dot plot, bars on one scale) as plain server-rendered markup, and the small client part that shows a mark's numbers under the pointer. |
| `src/components/` | The frame every page sits in (`Shell.tsx`: sidebar, top bar) and its loading shapes, Board (React Flow) and tiles, account and workflow modals, Runs page, the Wiring map used by the Wiring and Secrets pages, the zoom buttons of both maps, docs shell and Markdown renderer. |
| `brand/`, `src/components/Logo.tsx`, `src/app/icon.png` | The logo, the same as GWUA's: a flat cat face in four colour blocks (blue, green, yellow, red) with two white pill eyes, one ear up and one turned out. `brand/logo.png` is the drawing and `brand/logo-blink.gif` its lively form (it breathes, looks to each side, blinks and hops); both are copies of GWUA's `assets/logo.png` and `assets/logo-blink.gif`, so a change is made there (`assets/make_avatar.py` builds the gif) and copied here. `Logo.tsx` shows the gif in the sidebar and on the sign-in page, and the still drawing to a browser that asks for less motion. Run `python brand/make.py` (needs Pillow and Edge or Chrome) after a change to rebuild the browser tab icon `icon.png`, `favicon.ico`, `apple-icon.png`, the still `brand/logo-still.png` and the link preview picture `opengraph-image.png`; the layout of that picture is `brand/og.html`. |
| `src/lib/docs.ts`, `src/app/docs/` | The docs pages: page list, Markdown loading and section list, the `/docs` and `/docs/[slug]` routes. |
| `content/docs/`, `public/guide/` | The Markdown sources of these pages and the screenshots they use. Edit the `.md` files and push; the deploy task republishes them. |