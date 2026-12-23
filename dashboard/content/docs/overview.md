# AI YouTube Channel

GitHub Actions that make short videos by themselves. Finished files land on the `videos` branch. Nothing runs on your PC except two one-time token commands.

## What it makes

| Workflow | Output | How it runs | Needs |
|---|---|---|---|
| Generate - NotebookLM fact short | 60-75 s NotebookLM Video Overview in its own vertical "short" format (16:9 formats by hand, re-framed to 9:16 with a whiteboard panel + hook question), uploaded as a Short, on a fresh topic an LLM picks from what was published before: a science short (physics and everyday mechanics first, as a "Why ..." question in Title Case; technology and ai less often) most of the time, a pop-culture one (Pokemon / Ben 10 / MCU in rotation) at most one in four, auto upload to YouTube and Instagram | Daily, due 7:00 am and 9:00 am IST (tried every 15 to 30 min until published, for 2.5 hours after each due time; the slot tuning may move a due time), 2 a day, or by hand | NOTEBOOKLM_MASTER_TOKEN_JSON + at least one upload account for group `nlm` (LLM key optional: without one topics come from topics.json) |
| Upload video | Uploads an already made video from the `videos` branch to every account of a group (no NotebookLM quota) | By hand, or called by the five generation workflows | at least one complete IG_USERn_* or YT_* account |
| Maintain, task `resume` | Runs the failed upload jobs of a finished run again (same video and captions, only the legs that failed): 10 minutes after the run ends and once more 30 minutes later. Not when more than an upload failed or when Instagram refused the video | Started by the upload workflow when a leg still fails after its own three tries; by hand with `task` = resume and `run_id` (`dry_run` = only say what it would do) | nothing of its own (the re-run uses the run's accounts) |
| Generate - Story video (folk art) | 55-60 s standalone folk art story that is not on the channel yet (never a repeat in any wording, never a saga continuation): something most people have not heard about a figure they know, opening on a question to the viewer, with the spoken words low in the frame as its only text (the first shot a close-up) and a cut or a move every 2 to 3 seconds in the first 10, script, 9:16 Short with captions, auto upload to YouTube + Instagram. Shorts only: the 16:9 render is gone from the workflow | Daily, due 7:30 am and 9:30 am IST (tried every 15 to 30 min until published, for 2.5 hours after each due time; the slot tuning may move a due time), 2 a day (what changed on 19 and 21 Dec: [Story video](/docs/story#what-changed-on-19-dec-and-why)), or by hand (own topic/script optional) | one LLM key, e.g. GEMINI_API_KEY + at least one upload account for group `story` |
| Generate - Stickman fact reel | 35 s vertical "did you know" fact with animated stick figures, hook question + answer + why, auto upload | Daily, due 8:00 am and 10:00 am IST, 2 a day, started by the dashboard's trigger (tried every 15 min for 2.5 hours after each due time; GitHub's cron for it is still off and nothing runs while no upload account is tagged `stickman`, see [Stickman fact reel](/docs/stickman#schedule-and-guard)), or by hand (own fact/script optional) | one LLM key, e.g. GEMINI_API_KEY + at least one upload account for group `stickman` |
| Generate - Fact video (Meta AI) | 60-75 s Kurzgesagt-style flat-vector explainer (9:16 Short) on a "why / how" fandom fact (Ben 10, Pokemon, MCU), planned with the `video-skill` method by **Meta AI** through a temporary endpoint on the runner (no LLM API key), auto upload to its own Instagram page only (group `fact`) | Daily, due 6:30 am IST (retried every 15 to 30 min for 2.5 hours while the day's video is missing; nothing is made while no Instagram page is tagged `fact`), or by hand (see [Fact video](/docs/fact)) | META_AI_DATR + META_AI_ECTO_1_SESS cookies + an Instagram page tagged `fact` |
| Generate - Mythology video (Meta AI) | 45-60 s 9:16 animated Hindu mythology short: **Meta AI** writes the five-scene plan and paints backgrounds and characters, ffmpeg animates the cutouts (no LLM API key, no video model), auto upload to the story channel's Instagram account and to its own YouTube channel (VedaVibe, group `mythology`) | Daily, due 8:30 am IST (retried every 15 to 30 min for 2.5 hours while the day's video is missing), or by hand (see [Mythology video](/docs/mythology)). Off the story channel on YouTube since 20 Dec | META_AI_DATR + META_AI_ECTO_1_SESS cookies + at least one Instagram account for group `story` or a YouTube channel tagged `mythology` |
| Maintain - Notes, secrets, checks, dashboard | Everything that keeps the channels running but makes no video, in one workflow. What started a run (a schedule, a push to `dashboard/`, or `task` by hand) decides which jobs run; the run is named after its task and the other jobs show as skipped. The tasks `resume`, `check`, `secrets` and `deploy` have rows of their own in this table. **notes**: reads the YouTube Analytics of every upload channel, matches each video to the workflow and genre that made it, asks **Meta AI** for short notes on what kept viewers and what lost them, and writes `notes/<group>.md` for every upload group the channels name (`notes/story.md`, `notes/nlm.md` today) to the `videos` branch; the next generation runs put those notes into their topic and script prompts (see [Audience feedback](/docs/feedback)). The notes and slots tasks also write `notes/told-<group>.txt`, the title of every upload on the group's channels, which the story, mythology and NotebookLM pickers read so that nothing on a channel is told or asked again. **slots**: works out, per generator, whether its channel's videos do clearly better in another hour of the day, moves the due time there for a 3-day trial and moves it back when that did not work; the decision goes to `notes/slots.json`, which the guard jobs and the dashboard read (see [Slot tuning](/docs/feedback#slot-tuning)). **report**: the numbers only, for every YouTube upload account the last uploads with views, the share of plays that went past the first frame (viewed vs swiped away), average view and % watched, likes, shares, subscribers gained, where viewers drop off and where the views came from (Shorts feed vs browse / suggested / search), in the run summary and the `analytics` artifact; read-only, ~1 min. Every YouTube query ends with a **monetization meter** per channel (subscribers, Shorts views of the last 90 days, long-form watch hours of the last 365 days, pace, and the distance to each Partner Program tier; `notes/meter.json`, shown on the dashboard's account tiles, see [Monetization meter](/docs/feedback#monetization-meter)). **cleanup**: deletes media older than `keep_days` (14) from the `videos` branch in every folder (folk-art stories leave `videos.json`; the other indexes keep their entries marked `pruned` so topic history and analytics matching survive), then rewrites the branch as one commit so git history stops holding every deleted video (the repo had reached 1.4 GB in a month) | notes every other day at 3:53 am IST (before the first generation slot); slots daily at 4:23 am IST; cleanup Mondays 2:00 am IST, when nothing else runs; or by hand with `task` = notes / slots / report / cleanup (`days`, `videos`, `use_meta`, `reset_slots`, `keep_days`, `dry_run`) | notes / slots / report: the YouTube upload accounts, with "YouTube Analytics API" enabled in the OAuth client's Google Cloud project for watch time and drop-off; Meta AI cookies optional for notes (without them the notes come from fixed rules). cleanup: nothing |
| Maintain, task `check` | Two jobs. **quotas**: probes LLM keys and the TTS voice, checks remaining Actions minutes when BILLING_TOKEN is set. A provider counts as usable when any of its models answers: a model out of quota is passed over for the provider's next one, the way generation does it (the generators' own pre-run check works the same). **metaai**: installs the Meta AI endpoint on a runner, checks the cookies, sends one chat completion and one image request and prints the reply in the run summary | By hand, `task` = check (both jobs), check-quotas or check-metaai | quotas: one LLM key to pass; metaai: the META_AI_* cookies |
| Report failure (action) | Not a workflow but a composite action (`.github/actions/report-failure`), the last job of every generation workflow: opens / updates one `pipeline-failure` issue when a daily run fails, closes it on the next success. Expected stops (no upload account, NotebookLM quota used up, not enough Actions minutes) are not failures: the run cancels itself (grey **Cancelled**) and the reason is in the run's summary | Runs at the end of every daily run | nothing |
| Maintain, task `secrets` | Two jobs in order, one run a day. **extend** keeps every Instagram token alive without a human: a Facebook-login user token is swapped once for the connected Page's token, which has no expiry date; an Instagram-login token is refreshed with Meta (another 60 days from today). A new token is checked before it is written back into its secret (`IG_USERn_TOKEN`, `IG_ACCESS_TOKEN` or the entry in `IG_ACCOUNTS_JSON`); a ledger of names, states and dates goes to `status/instagram.json` on the `videos` branch. **watch** then checks every login that can expire and publishes what has to be renewed, when and how, as a feed (`status/secrets.json` on the `videos` branch) that the morning brief reads (see [Expiry reminders](#expiry-reminders-before-a-login-dies)). The watch job runs whatever the extend job ended with | Daily 6:05 am IST, or by hand (`task` = secrets / secrets-extend / secrets-watch; `dry_run` = extend probes, identifies and reports, nothing written; `warn_days`, `seed` for the watch job) | the IG_* accounts + SECRETS_WRITE_TOKEN for the extend job (without it that job only probes, with a warning); the watch job checks what is there, nothing to add |
| Maintain, task `deploy` | Uploads `dashboard/` to Vercel (production) with the Vercel CLI; Vercel's own Git integration is not connected, so bot pushes never reach it | When a push to `main` changes `dashboard/`, or by hand (`task` = deploy) | VERCEL_TOKEN |
| Maintain, task `reupload` | Gives a Short that the Shorts feed never showed one more upload: a pipeline Short on a YouTube channel that is 1 to 3 days old and still under 100 public views is deleted, and the same file is uploaded again with the same title, description, thumbnail and owner comment. Each video once, at most 2 per channel and day; videos uploaded by hand are never touched (see [Second upload](#second-upload-for-a-short-with-no-views)) | Every hour from 12:02 to 6:02 pm IST; a channel acts at a random time of its own each day, only after the day's own videos are out and never at or after 7 pm IST. By hand with `task` = reupload (`dry_run` = only say what it would do) | the YouTube upload accounts, nothing new |

Every post goes out in the morning (since 21 Dec). Over the month before, the uploads that went out in the morning had the most views on both YouTube channels (story channel: a median of 931 views for Shorts posted from 7 to 8 am against 604 for 3 to 4 pm, 135 for 11 am to 1 pm and 16 after 5 pm; fact channel 62 against 44) and the most likes on Instagram (a median of 22 against 8.5 on the story channel's page). On the days that had both a morning and an afternoon Short the two were about even (5 to 4 on the story channel, 6 to 9 on the fact channel), so this is a lead from a small sample, not a proof. The order, as IST due times (a video is live 20 to 30 minutes later): 6:30 am the fact reel (DailyWizs on Instagram), 7:00 am and 9:00 am the NotebookLM Shorts (fact channel, YouTube and Instagram), 7:30 am and 9:30 am the folk-art stories (story channel on YouTube, Pauranik Katha on Instagram), 8:30 am the mythology reel (VedaVibe on YouTube and Pauranik Katha on Instagram, an hour from each story). A workflow's two videos are two hours apart and the workflows half an hour apart. Until 19 Dec the story channel also had the mythology short; three uploads a day did not hold its Shorts-feed reach (about 1,000 views a Short from 11 to 16 Dec, 7 to 136 on 18 and 19 Dec): the Shorts that got under 20 views in that week were all the third or a later upload of their day, so no channel gets more than two Shorts a day now. Those are the configured times (`DUE_UTC` in each workflow file); the [slot tuning](/docs/feedback#slot-tuning) may move one to the hour the channel's videos do best in and back when that did not work, so the dashboard board, not the workflow file, shows what is in force today.

A scheduled slot of the NotebookLM, story and stickman workflows only runs while fewer than 2 videos for today (UTC) exist for that workflow (1 for the fact and mythology videos); otherwise the guard job skips it. It counts two ways and takes the higher number: entries in the workflow's index on the `videos` branch (`nlm.json`, `videos.json`, `stickman.json`, `explainer.json`, `mythology.json`) and today's runs of that workflow whose make job succeeded (a video that was made but never reached the index still counts; on 27 Nov one lost publish step let six fact Shorts out in a day). If GitHub's API cannot be read the slot is skipped and the next one retries. A slot that arrives before the day's first due time also does nothing (`nothing due yet`): GitHub has been delivering cron events 15 to 17 hours late (Dec 2026), so yesterday's evening slots can land this morning; without that rule the 16 Dec mythology video went out at 12:16 pm instead of its 7 pm slot of the time. The dashboard's trigger below keeps the real windows. Manual runs ignore the guard, except runs started with the `auto` input on (that is how the dashboard's external trigger starts them, see below). A story rendered in both formats counts as one entry. The fact and mythology workflows use the same guard with a target of 1. The crons of all four workflows tick every 30 minutes from about 6:40 am to 9:20 pm IST (on :07/:37, :17/:47 and :22/:52 so their pushes stay apart), and the guard lets a tick work only while a video due by then is missing and the latest due time is less than 2.5 hours old (`--window`, default 150 minutes: a video that could not be made in that time is skipped rather than posted hours later, since on the story channel every upload after 4:30 pm IST got under 20 views; a video missed in the morning is still made up for in the afternoon window), so the retries follow the due time wherever the slot tuning puts it. Even when you give your own script, the story and stickman workflows still need an LLM key: the model writes the scene code.

**If GitHub's cron never fires** (it happens: scheduled runs are simply not created, nothing in the UI says why) the dashboard in `dashboard/` has an endpoint, `/api/trigger`, that Vercel's own scheduler calls every 15 minutes from 6 am to 9 pm IST (any other scheduler, such as cron-job.org, can call it too). It reads the same indexes and `notes/slots.json`, works out which of the five workflows is due right now (same due times as the guard, for 2.5 hours after each) and starts it through the GitHub API with `auto=true`, so the guard job above still applies. Setup is on the [Dashboard](/docs/dashboard) page.

## Setup

### From scratch on your PC (optional)

`setup.ps1` (Windows) and `setup.sh` (macOS / Linux) at the repo root check the prerequisites (git, Python 3.11+, Node 20+, ffmpeg, the `gh` CLI), create `.venv`, install every `pipeline/*/requirements.txt`, run `npm install` for the dashboard and copy `dashboard/.env.example` to `.env.local`. With `-Secrets secrets.env` (`--secrets secrets.env`) they also push a `NAME=value` file to the repo with `gh secret set` / `gh variable set`, so all the names below can be entered in one file instead of one by one in the browser (`secrets.env` is git-ignored; delete it afterwards). Add `-MetaAI` / `--meta-ai` to also install the Meta AI browser stack (Node package `agent-browser` plus Chromium) for running the fact and mythology pipelines locally. Nothing in the workflows depends on this; it is the same list of steps done for you.

### NotebookLM short (3 steps)

1. Get the NotebookLM token (throwaway Google account, run once on your PC):

   ```bash
   pip install "notebooklm-py[headless,browser]"
   notebooklm login --master-token --account throwaway@gmail.com
   ```

   Print the token file as **one line** and copy the output (a multi-line secret makes GitHub mask `{` and `}` and silently drop job outputs):

   ```bash
   python -c "import json,os;print(json.dumps(json.load(open(os.path.expanduser('~/.notebooklm/profiles/default/master_token.json')))))"
   ```

2. Repo > Settings > Secrets and variables > Actions > New repository secret > `NOTEBOOKLM_MASTER_TOKEN_JSON` > paste that single line.

3. Actions tab > **Generate - NotebookLM fact short** > Run workflow. Done. It now runs daily.

### Story video and stickman fact reel (1 step)

Create a free Gemini key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and add it as secret `GEMINI_API_KEY` (any other provider from the table below works too). Then Actions > **Generate - Story video (folk art)** or **Generate - Stickman fact reel** > Run workflow. No NotebookLM token needed.

### Uploads (optional)

Without upload accounts the workflows still make the videos and publish them to the `videos` branch. To post them:

- Instagram: [NotebookLM short, section 2](/docs/notebooklm#2-instagram-upload-optional) (screenshots, ~10 min, free) -> `IG_USERn_ID` + `IG_USERn_TOKEN`
- YouTube: [section 3](/docs/notebooklm#3-youtube-upload-optional) -> one Personal-mode Google Cloud project per channel (`YT_USERn_CLIENT_ID` + `YT_USERn_CLIENT_SECRET`) and its `YT_USERn_REFRESH_TOKEN`, all three pushed from your PC by `python pipeline/renew_secrets.py --only youtube --yt-user n --client-id ID --client-secret SECRET` while logged in as that channel
- Then add `*_FOR` so each account only receives one workflow's videos (next section)

### When a login dies (1 command)

Three logins cannot be renewed by the workflows themselves: the meta.ai cookies (fact video, mythology video, Meta-written notes), the NotebookLM master token (fact short) and, rarely, a YouTube token (they come from Personal-mode projects and do not expire, but one dies if the app is removed in the Google account or its project is deleted). The failed run's log and its `pipeline-failure` issue say which one (`Meta AI cookies expired` / `NotebookLM auth failed` / YouTube `invalid_grant`). On your PC, with `gh auth login` done once:

```bash
python pipeline/renew_secrets.py                    # Meta AI + NotebookLM: a browser window per login, then the secrets are pushed
python pipeline/renew_secrets.py --only meta        # or --only notebooklm; --out secrets.env to paste by hand instead
python pipeline/renew_secrets.py --only youtube --yt-user 1   # channel 1: Google sign-in, names the channel, pushes YT_USER1_*
```

It never prints the values. For Meta AI it also starts the Meta AI check (**Maintain**, `task` = check-metaai) so the new cookies are tested on a runner. For YouTube the channel's OAuth client is remembered in `~/.ai-yt-channel/youtube/userN.json` after the first run (`--client-id` / `--client-secret` once, from [section 3](/docs/notebooklm#3-youtube-upload-optional)).

### Expiry reminders (before a login dies)

The **secrets** task of the **Maintain** workflow (`.github/workflows/maintain.yml`, 6:05 am IST daily, or by hand) is one run with two jobs: **extend** (next section) first, then **watch**, which checks every login that can expire and publishes the result as one small feed on the `videos` branch: `https://raw.githubusercontent.com/<owner>/<repo>/videos/status/secrets.json` (names, states, dates and the renewal steps; never values). The watch job runs whatever the extend job ended with (a red extend job means a token needs a human, and the feed has to say so); by hand, `task` = secrets-watch runs it alone. The job summary shows the same table. Per login:

- `IG_USERn_TOKEN`: exact expiry when the Graph API tells it (always with `META_APP_ID` + `META_APP_SECRET` set; otherwise only for a login that owns or develops the Meta app) or when the extender's ledger (below) dates the current value; else the probe plus an estimate of 60 days from the day the secret was last set (the watcher notices a changed value; on the first run pass `seed` = `IG_USER1_TOKEN=2026-11-21 IG_USER2_TOKEN=2026-12-13`, the "Updated" dates GitHub shows under Settings > Secrets)
- `YT_USERn_REFRESH_TOKEN`: a live token refresh (no expiry; the daily refresh also keeps the token in use, so Google's six-months-unused rule never applies)
- `META_AI_DATR` + `META_AI_ECTO_1_SESS`: no cheap probe exists (meta.ai needs a browser), so the latest finished run of the fact video, mythology video and Maintain workflows is the evidence (expired as soon as one of them says `Meta AI cookies expired`)
- `NOTEBOOKLM_MASTER_TOKEN_JSON`: the same `notebooklm auth check --test` the fact short runs
- `BILLING_TOKEN`, `SECRETS_WRITE_TOKEN`, `VERCEL_TOKEN`: expiry dates from GitHub / Vercel

`expiring` starts 14 days ahead (`warn_days`). The feed is made for [Google-Workspace-Update-Automation](https://github.com/vivek09thakur/Google-Workspace-Update-Automation): with its Script Property `EXPIRY_FEEDS` set to the URL above, the 8 am brief gets a **Secrets to renew** card with the steps and the one-line command for each item, and anything already dead is repeated at 6 pm. The watcher's private memory (salted fingerprints, first/last ok dates) lives in the Actions cache only, never on a branch.

### Instagram tokens that renew themselves

A long-lived Instagram token dies after 60 days. The **extend** job of the same task (`.github/workflows/maintain.yml`, 6:05 am IST daily, right before the watch job; by hand `task` = secrets-extend) makes sure that never matters, in an order that cannot break an upload:

1. the current token is probed (the same self-lookup the upload precheck does); a dead one cannot be extended and is reported as `expired` (red run, the renewal steps are in the watcher's feed and the brief)
2. the token is identified (`/me?metadata=1`, or `/me/accounts` when that answer carries no type; `debug_token` for the exact dates when Meta allows the look):
   - a **Facebook-login user token** (what "API setup with Facebook login" hands out; the pipeline's default `graph.facebook.com`) is swapped **once** for the token of the Facebook Page connected to the Instagram account (`/me/accounts`). Meta's publishing endpoints accept a Page token, and a Page token taken from a long-lived login has **no expiry date** - after the swap the account shows `permanent` every day and there is nothing left to extend. Meta only invalidates such a token on a password change or when the app is removed; the daily probe would turn red then
   - a token that is already a **Page token** is `permanent`: nothing to do
   - an **Instagram-login token** (`graph.instagram.com`) is refreshed with Meta's `refresh_access_token` (another 60 days from today); a token younger than 24 hours comes back unchanged (`unchanged`, the date is still recorded)
3. a **new** token is probed too, and a Page token must also answer `content_publishing_limit` (the publishing permission); one that Instagram rejects is never stored
4. the secret is updated with `gh secret set` (`IG_USERn_TOKEN`, `IG_ACCESS_TOKEN`, or the entry inside `IG_ACCOUNTS_JSON`); a failed write is `not_written` (red run) and harmless, because the old token keeps working

A user token whose Page is not visible to it (`unsupported`) keeps its 60-day life. The usual reason is a login that did not grant `pages_show_list` - the ledger lists the granted permissions - so the fix is a new token from the Meta app with `pages_show_list` ticked and the connected Page selected; the next run then swaps it. Until then the ledger carries Meta's exact date when `debug_token` answers (it only does for a Facebook account that owns or develops the app), the brief reminds you before it ends.

It needs one more secret, `SECRETS_WRITE_TOKEN`: a fine-grained GitHub token for this repo only with Repository permissions **Secrets: Read and write** (Metadata is added automatically). Without it the extend job only probes and publishes the ledger (check-only, a **Check-only** warning in the summary) rather than ask Meta for a token it cannot store, and the watch job still runs and lists the missing token. Two optional ones, `META_APP_ID` + `META_APP_SECRET` (the Meta app's App ID and App secret), let it ask `debug_token` with the app token, which Meta answers for every token of that app: exact dates for every token, and a Page token that Meta dates - the pasted user token was the 1-hour kind, not an extended one - is refused (`not_written`, red) instead of stored. Token values are never printed or published; the ledger `https://raw.githubusercontent.com/<owner>/<repo>/videos/status/instagram.json` carries names, states and dates, and the watch job takes the exact expiry (or "no expiry date") from it, so the brief shows real dates instead of estimates. `dry_run` (by hand) probes, identifies and publishes the ledger - including what a real run would do - without changing anything.

## Which account gets which video

Every workflow uploads with a **group** name: `nlm`, `story` or `stickman` (the mythology video also uses `story`, for the Instagram account it shares with the story video). An account is eligible when its `*_FOR` secret lists that group, is unset, or is `all`; a comma list such as `nlm,story` joins several groups. Two more groups are opt-in, only an account that names them is eligible: `mythology`, a YouTube channel for the [mythology video](/docs/mythology#its-own-youtube-channel) (it posts to Instagram through `story`), and `fact`, the Instagram page of the [fact video](/docs/fact#its-own-instagram-page), which posts nowhere else. The mythology video has its channel since 20 Dec (VedaVibe, `YT_USER4`); the fact video has its page since 20 Dec as well (DailyWizs, `IG_USER4`). The same group name decides which [audience notes](/docs/feedback) the channel feeds and the workflow reads, so a channel added here is in the feedback loop with nothing else to set up. One run makes one video and the same file goes unchanged to every eligible account on that platform. Every video is a 9:16 Short (YouTube Short + Instagram Reel); no workflow renders or uploads a 16:9 video any more, because the landscape uploads got a fraction of the Shorts' views on both channels.

Each generation workflow checks this in its first job (Pre-run check / Precheck): when the group has no eligible YouTube **and** no eligible Instagram account the run cancels itself there, before any video is made. It shows as grey **Cancelled** (not a red failure, no `pipeline-failure` issue) and the run's summary names the missing secrets under "Run stopped". One account on either platform is enough. The check is skipped only for a manual run with `upload=off` (artifact-only test).

The same applies to the other expected stops: NotebookLM daily video quota used up, or (with `BILLING_TOKEN`) not enough Actions minutes left. Only real problems (bad token, no usable LLM key, render or upload error) stay red and open the issue.

What a run recovers from by itself (after the failures of 22 Dec 2026 and a review of every generator the same day):

- **an LLM model out of quota, busy, cut off mid-reply or answering with nothing**: the pre-run check and every generator move on to the provider's next model, then to the next provider (Gemini first, OpenRouter's free models second);
- **Google failing a NotebookLM video** (`GENERATION_FAILED`): the video is asked for once more in the same notebook;
- **a video that was made but reached no channel** (the render, the publish step or every upload failed): the guard does not count it, so the next slot makes the day's video. A video that is on a channel is never made again, whether or not it reached the index;
- **an upload whose follow-up request fails** (thumbnail, owner comment, Reel permalink): the upload is recorded the moment the video is on the platform, so the retry never posts it twice;
- **an upload that still fails after its own three tries** (the platform down for longer than a few minutes): the run asks the **Maintain** workflow (task `resume`) to run its failed upload jobs again 10 minutes after it ends and, if they fail again, 30 minutes after that. Only the legs that failed are run, with the same video and captions, so a video that reached YouTube reaches Instagram too. Not done when more than an upload failed, when Instagram refused the video, or when someone re-ran the run meanwhile (`pipeline/resume_uploads.py`). While that re-run is still to come the guard keeps the slot, so no second video is made for it;
- **NotebookLM's five-hour allowance used up until after the retry window**: the pre-run check notes when it comes back (`notes/retry.json` on the `videos` branch), and the guard and the dashboard trigger open the window once more from that moment for 2.5 hours, not past 9 pm IST (`pipeline/retry_note.py`);
- **GitHub refusing a read or a dispatch for one workflow in the dashboard trigger**: that workflow is reported with its error and the others are still started;
- **the video's public URL not answering** when Instagram should fetch it: probed five times; if it still does not answer the job fails red instead of ending green with nothing posted;
- **a slow or silent LLM in the caption step**: fallback captions after 150 seconds, so a rendered story is always published;
- **one failed voice probe, a push that loses a race on `main`, a malformed plan or hashtags from the model**: tried again, or given a safe default, instead of costing the video.

What still stops a day's video: every LLM provider down or out of quota at once, the meta.ai cookies or the NotebookLM master token expired (renew them, above), NotebookLM's weekly allowance used up, or a failure that lasts through the whole 2.5-hour retry window after a due time.

| Workflow | Group | File(s) | Goes to |
|---|---|---|---|
| Generate - NotebookLM fact short | `nlm` | `reel.mp4` (9:16 = YT Short + IG Reel; a 16:9 overview is re-framed first) | every eligible YT / IG account (`_FOR` lists `nlm`, or unset / `all`) |
| Generate - Story video (folk art) | `story` | `shorts.mp4` (YT Short + IG Reel) | every eligible YT / IG account (`_FOR` lists `story`, or unset / `all`) |
| Generate - Stickman fact reel | `stickman` | `reel.mp4` | every eligible YT / IG account (`_FOR` lists `stickman`, or unset / `all`) |
| Generate - Fact video (Meta AI) | `fact` | `final.mp4` (IG Reel) | every IG account whose `_FOR` lists `fact`; no YouTube, not the fact channel |
| Generate - Mythology video (Meta AI) | `story` + `mythology` | `final.mp4` (IG Reel + YT Short) | every eligible IG account (`_FOR` lists `story`, or unset / `all`) and every YT account whose `_FOR` lists `mythology`; not the story channel on YouTube |

Current mapping, as the `*_FOR` secrets. The dashboard's Board draws the live version of this map, with a green dot on each account whose secrets are all set and a red dot where one is still missing (see `TODO.md`):

```
YT_USER1_FOR = story      # IExplainHinduism (YouTube)
YT_USER2_FOR = nlm        # crocodile.explains (YouTube)
YT_USER3_FOR = stickman   # third channel (planned)
IG_USER1_FOR = nlm        # crocodile.explains (Instagram)
IG_USER2_FOR = story      # Pauranik Katha (Instagram, planned)
IG_USER3_FOR = stickman   # daily.facts.challenge (Instagram), the stickman reel's page
YT_USER4_FOR = mythology  # VedaVibe (YouTube), the Meta AI mythology video's own channel
IG_USER4_FOR = fact       # DailyWizs (Instagram), the only place the Meta AI fact video posts
```

To check what a run will do, open the run > **Upload video / targets** job ("Detect upload accounts"). Its log lists `upload accounts: youtube/user1, instagram/user1` and `not for group 'nlm': instagram/user2` for skipped ones. The upload jobs that follow are named `youtube / user1`, `instagram / user1` ... Set the optional `YT_USERn_NAME` / `IG_USERn_NAME` secret to the channel / page name: it is shown in that job's summary next to `usern` so you can tell accounts apart (it never appears in job names or the detection log, which must stay secret-free).

### Manual upload

Actions > **Upload - YouTube / Instagram** > Run workflow re-posts a video that is already on the `videos` branch, without generating anything. A failed upload is run again twice by itself (the resume task, above); use this when those tries failed too, or for an older video. Actions > **Maintain** > Run workflow with `task` = resume and `run_id` = the run's id (the number in its URL) asks for the same re-run by hand; `dry_run` only says what it would do.

| Input | Default | What to enter |
|---|---|---|
| folder | required | folder on the `videos` branch: `nlm/<slug>-<run>`, `videos/<slug>-<run>`, `stickman/<slug>-<run>`, `explainer/<slug>-<run>` (fact) or `mythology/<slug>-<run>` (see README.md on that branch); must contain the video and `meta.json` |
| video | `reel.mp4` | `reel.mp4` (NotebookLM, stickman), `shorts.mp4` (story), `final.mp4` (fact, mythology) |
| group | `all` | `nlm`, `story`, `stickman` filter accounts through `*_FOR`; `mythology`, `fact` = only the accounts that name the group; `all` = every account |
| platforms | `youtube,instagram` | or `youtube` / `instagram` |
| yt_kind | `auto` | `auto` decides by the video's orientation (portrait = Short); `short` adds #Shorts; `video` only for an old 16:9 file |
| yt_privacy | `public` | `public`, `unlisted`, `private`; a channel's `YT_USERn_PRIVACY` secret (or `privacy` in `YT_ACCOUNTS_JSON`) overrides this |
| series | empty | series tag for the YouTube title; empty = the group's default, `none` = no tag (see below) |

### Second upload for a Short with no views

A Short on these channels is either picked up by the Shorts feed in its first day (hundreds of views) or it is not (under 20). The **reupload** task of the **Maintain** workflow (`pipeline/reupload.py`) gives the second kind one more upload:

- **which**: a video one of the pipelines made (its title is in `videos.json`, `nlm.json` or `mythology.json`) on a YouTube channel, published 1 to 3 days ago, with fewer than 100 public views. A video you uploaded by hand is in no index and is never touched. Instagram is not covered;
- **how**: the first copy is deleted, then the same file goes up again with the same title, description, thumbnail and owner comment. Deleted first, because YouTube rejects a file the channel already holds as a duplicate. Nothing is deleted before the video's folder is in hand; if the second upload then fails, or YouTube turns it down, the video is owed and the following runs upload it (up to 4 tries);
- **how often**: each video once (its second copy is left alone whatever it gets), at most 2 per channel and day, one per run;
- **when**: never at or after 7 pm IST; only once the day's own videos are out (every generator has reached its target or its window has closed) and no run is making or posting one; and per channel at a random time of its own each day between noon and 6 pm IST. The workflow ticks every hour from 12:02 to 6:02 pm IST and the first tick after that time acts. A run by hand does not wait for the time;
- **the log**: `notes/reuploads.json` on the `videos` branch and the run summary list every re-upload with the views of the first copy and, from later runs, of the second, so after a week the log itself says whether a second upload helps;
- **off switch**: repository variable `REUPLOAD` = `off`. By hand, `dry_run` only says what would be deleted and uploaded.

### Series tag and owner comment

Two things every YouTube upload does for the subscribe count, both in `pipeline/notebooklm/upload_youtube.py`:

- **Series tag.** The title gets ` | <series>` when it still fits in YouTube's 100 characters together with ` #Shorts` (otherwise the tag is dropped, never the title): group `story` -> `Indian Folk Tales`, group `nlm` -> `Explained in 60 Seconds`, stickman none. On the channel page, in search and under suggested videos the uploads then read as one series instead of unrelated clips. The `series` input of the upload workflow overrides it (`none` turns it off).
- **Owner comment.** Right after the upload the channel posts one comment under its own video: the question the generator asked its LLM for (`comment` in `meta.json`: the folk story's `captions.py`, the fact video's script, the NotebookLM title step), or a stock "What should we cover next?", followed by the workflow's CTA line. A question in the first comment gets replies, which is the engagement YouTube ranks on, and asks for the subscribe without taking narration time. Posting needs the `youtube.force-ssl` scope; a refresh token minted before 19 Dec 2026 lacks it and the upload log shows a warning (`comment not posted: the refresh token lacks the youtube.force-ssl scope`) while the upload itself is unaffected. Re-mint once per channel with `python pipeline/renew_secrets.py --only youtube --yt-user n` and the next upload comments. The run summary shows the final title and whether the comment went up.

So "stickman + youtube" = every eligible YouTube channel: the one whose `YT_USERn_FOR` lists `stickman`, plus any channel with `_FOR` unset or `all`. For an artifact-only NotebookLM test set both `publish=false` and `upload=off`; `publish=false` alone still uploads.

## Dashboard

`dashboard/` is a small read-only Next.js app (deployed on Vercel by the deploy task of the Maintain workflow, Root Directory `dashboard`). It draws the pipeline as a board: workflows on the left, accounts on the right, arrows for who posts where. A Runs page lists today's videos with their upload results and the recent runs; a Wiring page draws every secret and variable, which workflow reads it, what each workflow writes to the `videos` branch, what reads that back and which channel gets the result, with the live state of each secret on top (click anything to see its connections and when it last changed; "Show the feedback loop" lights up the Maintain notes cycle); the Secrets page is that same map opened on the inputs. Nothing can be changed from there. It also serves these docs at `/docs`, which needs no sign-in. It needs a fine-grained GitHub token and a user list; see the [Dashboard](/docs/dashboard) page for the token permissions, environment variables and Vercel steps. The workflows never read this folder, and Vercel is not connected to the repo: that task redeploys only when a push to `main` changes something inside `dashboard/`.

## All secrets and variables

Repo > Settings > Secrets and variables > Actions. Rows marked **Secret** go in the Secrets tab, **Variable** in the Variables tab. `n` = 1, 2, 3 ... "one of" = at least one working LLM key is needed by the story and stickman workflows (and by Pre-run check); NotebookLM needs none. `provider=auto` probes the keys in the order gemini, mistral, cerebras, meta, openrouter, openai, anthropic and uses the first usable one (a key that is only rate-limited or busy still counts as usable and is retried). A probe that gets no answer at all is retried three times over about a minute; if nothing better answers, the run still goes ahead with that provider and a warning, because the generation step retries and falls back across keys on its own. Only keys that were actually rejected or are out of credits fail the check.

### Generation

| Name | Type | Required? | What / how to get it |
|---|---|---|---|
| NOTEBOOKLM_MASTER_TOKEN_JSON | Secret | NotebookLM short | `master_token.json` as one line, see [Setup](#notebooklm-short-3-steps); renew with `python pipeline/renew_secrets.py --only notebooklm` |
| GEMINI_API_KEY | Secret | one of | free: [aistudio.google.com/apikey](https://aistudio.google.com/apikey) > Create API key (default model `gemini-3.8-flash`) |
| MISTRAL_API_KEY | Secret | one of | [console.mistral.ai/api-keys](https://console.mistral.ai/api-keys) |
| CEREBRAS_API_KEY | Secret | one of | [cloud.cerebras.ai](https://cloud.cerebras.ai) > API Keys (free tier) |
| META_AI_API | Secret | one of | Meta Model API key from [dev.meta.ai](https://dev.meta.ai) (paid). Not an Instagram token |
| OPENROUTER_API_KEY | Secret | one of | [openrouter.ai/settings/keys](https://openrouter.ai/settings/keys) (default model is a `:free` one, works with a $0 balance) |
| OPENAI_API_KEY | Secret | one of | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) (API credits, not ChatGPT Plus) |
| ANTHROPIC_API_KEY | Secret | one of | [console.anthropic.com](https://console.anthropic.com) > API Keys (API credits) |
| AZURE_SPEECH_KEY | Secret | optional | Azure portal > create a **Speech** resource > Keys and Endpoint. Without it narration uses free edge-tts (same voice names, default `en-US-ChristopherNeural`, a deep male voice; the NotebookLM short keeps NotebookLM's own narrator) |
| AZURE_SPEECH_REGION | Variable | with Azure key | region of that Speech resource, e.g. `centralindia` |
| BILLING_TOKEN | Secret | optional | GitHub > Settings > Developer settings > [Fine-grained tokens](https://github.com/settings/personal-access-tokens) > Account permissions > **Plan: Read-only**. Lets Pre-run check stop a story / stickman run when the month's Actions minutes would run out (NotebookLM does not use it) |
| ACTIONS_INCLUDED_MINUTES | Variable | optional | your plan's included private-repo minutes, default `2000` (only an estimate input for the guard) |
| ACTIONS_ALLOW_OVERAGE | Variable | optional | `1` = keep running on paid minutes when included minutes are used up (your GitHub spending limit must allow it) |
| META_AI_DATR, META_AI_ECTO_1_SESS | Secret | fact + mythology video | the `datr` and `ecto_1_sess` cookies of a logged-in [meta.ai](https://www.meta.ai) session (browser DevTools > Application > Cookies, or `python pipeline/renew_secrets.py --only meta` which logs in and pushes them). The fact video, the mythology video, the Maintain workflow's audience notes and its Meta AI check (task `check-metaai`) use them; see [Fact video](/docs/fact#secrets) |
| META_AI_ABRA_SESS | Secret | optional | the `abra_sess` cookie of the same session, when present |

### Upload accounts

| Name | Type | Required? | What / how to get it |
|---|---|---|---|
| IG_USERn_ID, IG_USERn_TOKEN | Secret | per Instagram account | professional (Creator / Business) account id + token: [guide section 2](/docs/notebooklm#2-instagram-upload-optional), steps 2.1-2.7 with screenshots. `n` = 1 to 5 (the workflows pass each secret by name; for a sixth account extend the env blocks in `upload-video.yml` and the three daily workflows) |
| IG_GRAPH_HOST | Variable | optional | `graph.facebook.com` (default, Facebook-Login tokens) or `graph.instagram.com` for Instagram-Login tokens (`instagram_business_*` permissions, as in the guide). Set it if Instagram uploads fail with an OAuth / host error |
| YT_USERn_CLIENT_ID, YT_USERn_CLIENT_SECRET | Secret | per YouTube channel | Desktop OAuth client of that channel's own **Personal-mode** Google Cloud project (tokens never expire): [guide section 3](/docs/notebooklm#3-youtube-upload-optional) |
| YT_USERn_REFRESH_TOKEN | Secret | per YouTube channel | `python pipeline/renew_secrets.py --only youtube --yt-user n` on your PC, logged in as that channel (first time add `--client-id ID --client-secret SECRET`; [section 3](/docs/notebooklm#3-youtube-upload-optional)) |
| YT_CLIENT_ID, YT_CLIENT_SECRET | Secret | legacy / fallback | one shared OAuth client (External project, 7-day tokens while in Testing) used by any numbered channel without its own `YT_USERn_CLIENT_*`, and by the legacy account |
| YT_USERn_PRIVACY | Secret | optional | `public`, `unlisted` or `private` for that channel; overrides the workflow's `yt_privacy` input (default `public`) |
| IG_USERn_FOR, YT_USERn_FOR | Secret | optional | `nlm`, `story`, `stickman` or a comma list = which workflow may post there (unset / `all` = every workflow). See [above](#which-account-gets-which-video) |
| IG_USERn_NAME, YT_USERn_NAME | Secret | optional | channel / page name shown in the upload job summary next to `usern` |
| IG_USER_ID, IG_ACCESS_TOKEN, YT_REFRESH_TOKEN, IG_FOR, YT_FOR | Secret | legacy | old single-account names, still work as account `default` (`*_FOR` restricts them) |
| IG_ACCOUNTS_JSON, YT_ACCOUNTS_JSON | Secret | alternative | one-line JSON list instead of numbered secrets, e.g. `[{"user_id":"...","access_token":"...","name":"Facts","for":"stickman"}]` / `[{"client_id":"...","client_secret":"...","refresh_token":"...","name":"Facts","for":"stickman","privacy":"private"}]`; `"enabled":false` skips an entry. JSON YouTube entries do not inherit the shared client |
| SECRETS_WRITE_TOKEN | Secret | for the extend job of Maintain (task secrets) | fine-grained GitHub token ([Settings > Developer settings > Personal access tokens](https://github.com/settings/personal-access-tokens)), **this repo only**, Repository permissions **Secrets: Read and write** (Metadata read is added automatically); nothing else. The extend job uses it to write a new Instagram token back into `IG_USERn_TOKEN` (see [above](#instagram-tokens-that-renew-themselves)). Without it that job only probes (warning) and the tokens have to be renewed by hand every 60 days. The token itself may expire (up to 1 year, or never); the watch job reports its date like `BILLING_TOKEN`'s |
| META_APP_ID, META_APP_SECRET | Secret | optional | the Meta app's **App ID** and **App secret** (developers.facebook.com > your app > App settings > Basic). With them the extender and the watcher ask `debug_token` with the app token, which Meta answers for every token of that app: exact expiry dates instead of 60-day estimates, and a Page token that turns out to be dated (the pasted user token was a short-lived one) is refused instead of stored. Without them Meta only answers a token asking about itself when the login owns or develops the app |
| REUPLOAD | Variable | optional | `off` switches the second upload of low-view Shorts off (task `reupload` of Maintain); unset or anything else = on |

Numbered, legacy and JSON accounts are all combined, so define each real account once or it gets the video twice. `GITHUB_TOKEN` is provided by Actions; no extra token is needed for the `videos` branch or the failure issue.

### Dashboard

| Name | Type | Required? | What / how to get it |
|---|---|---|---|
| VERCEL_TOKEN | Secret | Maintain, task deploy | Vercel > Account settings > [Tokens](https://vercel.com/account/tokens) > Create, scoped to the team that owns the project. Only the deploy task of the Maintain workflow uses it; the project and team ids are in that job's `env` |

## Where things are

| Path | What |
|---|---|
| `.github/workflows/` | the workflows |
| `pipeline/notebooklm/` | NotebookLM short scripts, LLM topic picker (topics.json fallback) |
| `pipeline/stop_run.py` | shared helper: cancels the current run for an expected stop (reason in the run summary) instead of failing it |
| `.github/skills/folk-art-video/` | story video engine |
| `.github/skills/stickman-reel/` | stickman fact reel engine (`pipeline/stick/` scripts) |
| `.github/skills/video-skill/` | fact video planning method (vendored `pronovahq/video-skill`, MIT); `pipeline/explainer/` scripts, `pipeline/metaai/server.py` temporary Meta AI endpoint |
| `pipeline/mythology/` | mythology video: Meta AI plan + paintings, PIL chroma key, ffmpeg cutout rig |
| `pipeline/yt_analytics.py` | YouTube Analytics reader behind the Maintain workflow's notes, slots and report tasks; also the monetization meter (`notes/meter.json`) |
| `pipeline/ig_analytics.py` | Instagram insights reader (views, reach, saves, shares, watch time per Reel) behind the Maintain workflow's notes and report tasks |
| `pipeline/learn_feedback.py`, `pipeline/feedback.py` | Maintain, notes task: matches videos to workflow + genre, asks Meta AI for notes (rule-based fallback), writes `notes/`; `feedback.py` is the small reader the generators call to fetch the notes |
| `pipeline/secret_watch.py` | Maintain workflow, task secrets, watch job: probes every login that can expire and writes the `status/secrets.json` feed (names, dates, renewal steps; never values) that the morning brief reads |
| `pipeline/extend_instagram.py` | Maintain workflow, task secrets, extend job: identifies every Instagram token, swaps a Facebook-login user token for the connected Page token (no expiry date) or refreshes an Instagram-login token, verifies the new one, writes it back into its secret and keeps the `status/instagram.json` ledger (names, states, dates) the watch job reads |
| `pipeline/reupload.py` | Maintain workflow, task reupload: finds the pipeline Shorts of the last 3 days that stayed under 100 views, deletes the first copy and uploads the same file again (`pipeline/notebooklm/upload_youtube.py`), keeps the `notes/reuploads.json` log |
| `setup.ps1`, `setup.sh` | one-shot local setup: prerequisites, `.venv`, pip + npm installs, `.env.local`, optional push of a `secrets.env` file to the repo |
| `dashboard/` | read-only monitoring board (Next.js, Vercel) plus the `/api/trigger` endpoint; deployed by the deploy task of `maintain.yml`, root `.vercelignore` limits the upload to this folder |
| `dashboard/src/lib/wiring.ts` | the graph behind the Wiring page: every secret / variable, which workflow reads it, what each workflow writes and who reads that back. Edit it when a workflow gains or loses a secret |
| `dashboard/content/docs/` | these pages, as Markdown; the dashboard serves them at `/docs` without sign-in. Each folder's `README.md` is a one-paragraph stub that links here |
| `videos` branch | finished videos, `nlm.json` + `videos.json` + `stickman.json` + `explainer.json` + `mythology.json` indexes (the first three also drive the 2-a-day guard), `notes/<group>.md` audience notes per upload group (`story`, `nlm` today; + `.json` and `history/`), `notes/slots.json` publishing slots in force, `notes/meter.json` monetization meter, `status/secrets.json` expiry feed, `status/instagram.json` token ledger, `notes/reuploads.json` log of second uploads |

## Costs

A free setup is possible (NotebookLM free tier, Gemini / Cerebras free tiers, edge-tts, Meta and YouTube APIs), but not every option is free: Meta Model API, OpenAI, Anthropic, paid OpenRouter models and Azure Speech are billed, and `provider=auto` will pick a paid key if the free ones fail.

GitHub Actions minutes: unlimited on a **public** repo; a **private** repo gets 2,000 min/month on GitHub Free (3,000 on Pro), shared by all private repos of the account. Approximate use per run:

| Workflow | Minutes / run |
|---|---|
| Story video, `shorts` (the scheduled format) | ~45 (`both` formats ~80) |
| Stickman fact reel | ~35 |
| Generate - NotebookLM fact short | ~25 (mostly waiting on NotebookLM; the 9:16 re-frame adds about 1) |
| Fact video | ~20 (about 15 Meta AI replies at 20-30 s each, then a 5-7 min render) |
| Mythology video | ~18 (one plan reply, 10-15 paintings at 25-45 s each, then a 2-4 min render) |
| Maintain (notes task) | ~3-5 (analytics calls plus two Meta AI replies), every other day |
| Guard job on a skipped cron slot | ~1 (36 slots a day, about 30 of them skipped) |

At the current schedule (2 NotebookLM, 2 story, 1 fact, 1 mythology a day) that is roughly 220 min/day, about 6,600 min/month, so a private repo on the free plan stops after about 9 days. Options: make the repo public, run fewer videos a day (`DAILY_TARGET` and `DUE_UTC` at the top of each workflow file, and shorten the cron range; comment out the fact or mythology cron line), or a self-hosted runner. `BILLING_TOKEN` makes the story / stickman precheck stop before a run that would not fit (the run cancels itself, grey, reason in the summary); it warns instead when `ACTIONS_ALLOW_OVERAGE=1` or the account already uses paid minutes, and it is not fail-closed: without the token, or when the billing API call fails, the check is skipped and the run continues. On a **public** repo the precheck reports the runner row as "free" and does not count minutes at all (the billing API still lists them, but standard hosted runners are not billed there, so counting them would cancel runs that cost nothing).

### Known limits

| Limit | What to expect |
|---|---|
| YouTube upload quota | default 100 `videos.insert` calls per day per Google Cloud project, reset at midnight Pacific. Channels sharing the project share it; a story in both formats is 2 calls per channel |
| YouTube refresh tokens | OAuth consent screen left in **Testing** gives 7-day refresh tokens, and Google's console has been refusing **Publish app** for personal apps since Oct 2026 ("complete your configuration on the Branding page" with nothing missing). The way out that needs no publishing (both channels run on it since 16 Dec 2026): for each channel's Google account create a project in **Personal mode** ([console.cloud.google.com/auth/overview/personal](https://console.cloud.google.com/auth/overview/personal), logged in as that account), add a Desktop OAuth client, store it as `YT_USERn_CLIENT_ID` + `YT_USERn_CLIENT_SECRET` and mint `YT_USERn_REFRESH_TOKEN` with `python pipeline/renew_secrets.py --only youtube --yt-user n --client-id ID --client-secret SECRET` (one command, pushes all three). Personal-mode tokens have no 7-day expiry and need no verification; only the account that created the project can authorise it, which is exactly the one channel. An existing External project cannot be switched to Personal mode. The precheck tries every token before a video is made and cancels the run when they are all dead, so an expired token costs a red run, not a video that never reaches the channel |
| YouTube visibility | per the current API docs, uploads from unverified projects are **not** forced to private. If a video lands private, check the `yt_privacy` input / `YT_USERn_PRIVACY` and the channel's default upload settings |
| YouTube thumbnails | the uploader sets `thumb.jpg` as the custom thumbnail. YouTube only allows that on a **phone-verified** channel; otherwise the log shows `thumbnail not set (403)` and the video keeps an auto-picked frame. Verify once at youtube.com/verify while signed in as that channel, then the next upload gets its poster (re-post an older one with **Upload - YouTube / Instagram**) |
| Instagram | the Graph API downloads the video from a public URL. Public repo: the `videos` branch raw URL only; if the publish step failed the Instagram upload is skipped with a warning (YouTube still goes out). Private repo: the file is parked about 1 hour on tmpfiles.org, i.e. briefly public, and that host can be down. One attempt when Instagram rejects the video, up to 3 for network trouble. The `thumb.jpg` published next to the video is sent as the Reel's cover (public repo only; otherwise Instagram picks a frame) |
| Instagram tokens | the token from the guide (configuration template) does not expire; the account must be an app tester (no App Review) |
| NotebookLM | free accounts get a few Video Overviews per day, reset around 1:30 pm IST. The 2-a-day schedule is a target; the precheck shows the remaining quota, and a run that hits the limit cancels itself (grey) instead of failing |
| YouTube Analytics `accessNotConfigured` (Maintain workflow, notes and report tasks) | the OAuth client's Google Cloud project has the Data API on but not the **YouTube Analytics API**. Enable it once at APIs & Services > Library (the link is in the run log) and run again; the tokens already carry the scope. Until then both work from the public counts only (views, likes, comments): no watch time, drop-off or traffic-source findings, and the audience notes are thinner |
| "GitHub detected that this workflow file may be malicious" / **Approve and run** on a manual run | GitHub holds workflows that look like credential theft (public repos, since July 2026). While a workflow is held, scheduled runs are not created at all, so the daily videos silently stop. The usual trigger is reading the whole secrets context (`toJSON(secrets)`) into one variable; these workflows name every secret explicitly instead, so keep it that way when editing them |
| Scheduled runs never appear (no run with trigger "scheduled" for a whole day, nothing held, nothing disabled) | GitHub-side; only Support can see why. Use the dashboard's `/api/trigger` endpoint, called by Vercel's scheduler (or any other, e.g. cron-job.org), so publishing does not depend on GitHub's cron at all; see [Dashboard](/docs/dashboard) |
