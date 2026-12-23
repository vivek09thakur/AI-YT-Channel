# NotebookLM short

Twice a day (due 7:00 am and 9:00 am IST, tried every 15 to 30 minutes until published, for 2.5 hours after each due time, and once more for 2.5 hours from the moment NotebookLM's five-hour allowance comes back if that stopped the tries) or by hand, this workflow:

- asks an LLM for a fresh topic, looking at the shorts already published (`nlm.json`) and at every title on the channel
  itself (`notes/told-nlm.txt`, written by the Maintain workflow): the index only knows this workflow's shorts, and the
  channel asked the curveball question on 20 and 21 Dec because the first one came from the fact video. A pick that
  shares 60 % of its meaningful words with a title on the channel, or is contained in one, is sent back; one that passes
  is shown to the LLM once more with the question "is this one of these, asked in other words?". Two lanes: science most of the
  time, pop culture at most one short in four (only when the three newest published shorts were all science). Science
  lane: physics and the mechanics of everyday things first (this channel's breakouts, 900-1150 views, are all physics
  "Why ..." shorts), then space and body science; technology and ai at most one in five and never when one of them went
  out in the last four. Topics are "Why ..." (or "How ...") questions in Title Case, and the short runs 60-75 s. Pop-culture
  lane: a "why / how" question about Pokemon, Ben 10 or the MCU
  (random, never the franchise that just went out; only what the official games, films and series show, nothing from the
  last six months). With no LLM key it picks a random unused topic from `topics.json` with the
  same rules. Once the Maintain workflow has written `notes/nlm.md` on the `videos` branch (see
  [Audience feedback](/docs/feedback)) the notes go into the same prompt, and the log says `audience notes: N lines`
- lets NotebookLM research it on the web
- makes NotebookLM's own ~60 s vertical "short" (9:16, fixed look): question hook, clear explanation, "subscribe and follow us" line
- cuts the NotebookLM end card
- uploads it as a YouTube Short + Instagram Reel. The 16:9 formats (`format` = brief / explainer / cinematic, by hand)
  are laid into a vertical 9:16 whiteboard canvas with the title question above it (`pipeline/notebooklm/reframe_vertical.py`)
  first. Every upload is a Short: the 16:9 uploads got 2-5 views each, the Shorts 60+, so there is no switch to upload
  the 16:9 original any more (NotebookLM styles only its 16:9 formats, so the re-frame is the way to a styled 9:16)
- writes a title, description and hashtags (NotebookLM's own tags for the topic, then the genre's trending set from `pipeline/social.py`: `#shorts` + 14 on YouTube, `#reels` + 29 on Instagram)
- saves everything to the `videos` branch under `nlm/`
- uploads to every YouTube and Instagram account you configured (optional)

Where to add secrets: repo > Settings > Secrets and variables > Actions > New repository secret.

LLM key (optional): any one of `GEMINI_API_KEY` (free: aistudio.google.com/apikey), `MISTRAL_API_KEY`, `CEREBRAS_API_KEY`,
`OPENROUTER_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`. It is only used to pick the topic; the story and stickman
workflows use the same secrets, so nothing extra is needed when one of them is already set up. `PROVIDER` at the top of
the workflow file forces a provider (default `auto` = first working key, free tiers first).

---

## 1. NotebookLM token (required)

Use a throwaway Google account, not your main one.

- On your PC run:

  ```bash
  pip install "notebooklm-py[headless,browser]"
  notebooklm login --master-token --account throwaway@gmail.com
  ```

- A browser opens, log in with the throwaway account
- Print the token file as ONE line and copy the output:

  ```bash
  python -c "import json,os;print(json.dumps(json.load(open(os.path.expanduser('~/.notebooklm/profiles/default/master_token.json')))))"
  ```

- Add secret `NOTEBOOKLM_MASTER_TOKEN_JSON` and paste that single line

Why one line: GitHub masks every line of a multi-line secret. A pretty-printed JSON gives masks like `{` and `}`, and GitHub then silently drops any job output containing them, which breaks the upload job. The Precheck warns if the secret is multi-line.

Check it worked: Actions tab > **Generate - NotebookLM fact short** > Run workflow. The first job, Precheck, must be green.

Renewing later (the run fails with `NotebookLM auth failed - re-mint the master token`): one command on your PC does the login, the one-line conversion and the secret update (`gh auth login` once beforehand):

```bash
python pipeline/renew_secrets.py --only notebooklm            # add --account other@gmail.com --fresh to switch accounts
```

---

## 2. Instagram upload (optional)

Free. Takes about 10 minutes. Everything below is on developers.facebook.com unless the step says phone.

### 2.1 Instagram account

- Phone: Instagram > Settings and activity > Account type and tools > Switch to professional account > Creator
- Personal accounts cannot use the API

### 2.2 Create the Meta app

- Go to developers.facebook.com > My Apps > Create App
- App details: any name, your email, Next
- Use cases: left filter **Content management** > tick **Manage messaging and content on Instagram** > Next

  ![Use case](/guide/meta-01-use-case.jpg)

- Business: I don't want to connect a business portfolio yet > Next
- Requirements: Next > Create app

  ![Dashboard](/guide/meta-02-dashboard.jpg)

### 2.3 Permissions

- Dashboard > click **Customize the Manage messaging & content on Instagram use case**
- On **Permissions and features** click Add on these three:
  - `instagram_business_basic`
  - `instagram_business_content_publish`
  - `instagram_business_manage_insights` (lets the Maintain workflow's report read views, reach, saves and shares per Reel; without it the report shows likes and comments only)

  ![Permissions](/guide/meta-03-permissions.jpg)

### 2.4 Add the Instagram account as tester

- Left sidebar > App roles > Roles > Add people
- Pick **Instagram Tester** (last option) > type the Instagram username > Add

  ![Add tester](/guide/meta-05a-add-tester.jpg)

- Phone: Instagram > Settings and activity > Apps and websites > Tester invites > Accept

### 2.5 Business portfolio and configuration

- Use cases > Customize > **API setup with Unified login**
- It says a business portfolio is mandatory: click **+ Business portfolio** > Create new > any name > Create (free, no company needed)

  ![Business portfolio](/guide/meta-04-business-portfolio.jpg)

- Section **1. Configure your app** > Create configuration > **Create from template**. The template token never expires.

  ![Config template](/guide/meta-05-config-template.jpg)

### 2.6 Get ID and token

- Section **2. Generate access tokens**: the account is listed with a number under it. That number is the user ID.
- Click **Generate token** > Continue with Instagram > log in as that account > pick the portfolio > tick the account > Allow > copy the token

  A token carries the permissions the app had when it was generated: after adding a permission (say `instagram_business_manage_insights` on an older app) generate the token again and update the secret.

  ![Generate token](/guide/meta-06-generate-token.jpg)

### 2.7 Add secrets

| Secret | Value |
|---|---|
| IG_USER1_ID | the number under the account |
| IG_USER1_TOKEN | the token |
| IG_USER1_NAME | optional label, shown in the upload summary (job name stays `user1`) |
| IG_USER1_FOR | optional: which workflow may post here, `nlm`, `story`, `stickman`, `fact` or a comma list (unset = all but `fact`, see section 4) |

Skip sections 3 (webhooks) and 4 (App Review). Tester accounts can post without review.

The token lives 60 days, but you do not renew it by hand: the extend job of **Maintain** (task `secrets`) keeps it alive every morning - a Facebook-login user token is swapped once for the connected Page's token, which has no expiry date; an Instagram-login token is refreshed with Meta - and writes any new value into the secret ([Overview > Instagram tokens that renew themselves](/docs#instagram-tokens-that-renew-themselves)). That needs the repo secret `SECRETS_WRITE_TOKEN` (fine-grained GitHub token, this repo only, Secrets: Read and write) once. For the swap the login must include the connected Facebook Page (`pages_show_list`); the optional `META_APP_ID` + `META_APP_SECRET` give exact dates and stop a short-lived login from being swapped.

Private repo note: Instagram must fetch the video from a public URL, so the file is parked 1 hour on tmpfiles.org. Public repo: the videos branch raw URL is used directly, and a run whose publish step failed skips Instagram rather than posting from a temporary host (Instagram failed on every tmpfiles file on 27 Nov).

---

## 3. YouTube upload (optional)

One small Google Cloud project per channel, in **Personal mode**: its tokens never expire, need no verification and no consent-screen publishing. Do this once per channel, logged in to Google as that channel's account (free, no card):

- [console.cloud.google.com/auth/overview/personal](https://console.cloud.google.com/auth/overview/personal) > Select project: *Create a new project* > Application type **Desktop app** > name it > tick the user data policy > Continue. The dialog shows the client ID and client secret: keep both.
- APIs and services > Library > enable **YouTube Data API v3** and **YouTube Analytics API** in that new project (`personal-mode-app`).
- On your PC (with `gh auth login` done once, it pushes the three secrets itself and never prints them):

  ```bash
  pip install google-auth-oauthlib
  python pipeline/renew_secrets.py --only youtube --yt-user 1 --client-id ID --client-secret SECRET
  ```

- A browser opens, log in with the same channel account, allow. The script names the channel it got a token for, pushes `YT_USER1_CLIENT_ID`, `YT_USER1_CLIENT_SECRET` and `YT_USER1_REFRESH_TOKEN`, and keeps the client in `~/.ai-yt-channel/youtube/user1.json`, so a later renewal is just `--only youtube --yt-user 1`. To paste the values by hand instead add `--out secrets.env`, or print only the token with `python pipeline/notebooklm/yt_get_refresh_token.py --client-id ID --client-secret SECRET`. The same token covers upload, thumbnails, the channel's own comment under each upload (`youtube.force-ssl`; tokens minted before 19 Dec 2026 lack this one scope, so re-mint once to get the comments) and YouTube Analytics (read-only).

| Secret | Value |
|---|---|
| YT_USER1_CLIENT_ID | client ID of channel 1's Personal-mode project |
| YT_USER1_CLIENT_SECRET | its client secret |
| YT_USER1_REFRESH_TOKEN | minted by the script while logged in as channel 1 |
| YT_USER1_FOR | optional: which workflow may post here, `nlm`, `story`, `stickman`, `mythology` or a comma list (unset = all but `mythology`, see section 4) |
| YT_USER1_PRIVACY | optional: public, unlisted, private |
| YT_USER1_NAME | optional label, shown in the upload summary |

Second channel: repeat everything logged in as that account and store it as `YT_USER2_*`. A Personal-mode project only authorises the account that created it, so each channel needs its own; the shared `YT_CLIENT_ID` / `YT_CLIENT_SECRET` are only a fallback for accounts without their own pair.

Known limits:

- A classic **External** project left in Testing gives refresh tokens that die after 7 days, and Google's console has refused **Publish app** for personal apps since Oct 2026 ("complete your configuration on the Branding page" with nothing missing, home page and authorised domain do not help). An External project cannot be switched to Personal mode: make the Personal-mode project above instead. The precheck cancels the run with a clear message as soon as a token is dead.
- Default quota: 100 `videos.insert` calls per day per Google Cloud project (reset midnight Pacific); with one project per channel each channel has its own.
- Unverified app: per the current API docs uploads are not forced to private. If a video lands private, check `yt_privacy` / `YT_USERn_PRIVACY` and the channel's default upload settings.

---

## 4. More accounts

- Repeat the secrets with 2, 3, 4, 5 (`IG_USER2_ID`, `IG_USER2_TOKEN`, `YT_USER2_CLIENT_ID` ...). Five per platform are wired; a sixth needs the env blocks in `upload-video.yml` and the three daily workflows extended (the workflows name every secret explicitly: GitHub holds a workflow that reads the whole secrets context as potentially malicious, and its scheduled runs never start).
- Each account uploads in its own job. One bad token does not stop the others.
- Incomplete sets are skipped with a warning in the "Detect upload accounts" job.
- Old style single secrets `IG_USER_ID`, `IG_ACCESS_TOKEN`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` still work as account "default" (`IG_FOR` / `YT_FOR` restrict them).

### One channel per workflow (groups)

Each workflow uploads with a **group** name:

| Workflow | Group | What is uploaded |
|---|---|---|
| Generate - NotebookLM fact short | `nlm` | `reel.mp4` as YouTube Short + Instagram Reel (always 9:16: a 16:9 overview is re-framed before upload) |
| Generate - Story video (folk art) | `story` | `shorts.mp4` as YouTube Short + Instagram Reel (the only format the workflow renders) |
| Generate - Stickman fact reel | `stickman` | `reel.mp4` as YouTube Short + Instagram Reel (2 a day) |
| Generate - Fact video (Meta AI) | `fact` | `final.mp4` as Instagram Reel on the page tagged `fact` only (one a day, due 6:30 am IST; DailyWizs) |
| Generate - Mythology video (Meta AI) | `story` (Instagram) + `mythology` (YouTube) | `final.mp4` as Instagram Reel on the `story` accounts and as YouTube Short on the channels tagged `mythology` (VedaVibe); not on the story channel since 20 Dec (one a day, due 8:30 am IST) |

An account takes every group unless its `*_FOR` secret says otherwise (`nlm`, `story`, `stickman`, or a comma list). Two groups are opt-in and only go to an account that names them: `mythology`, a YouTube channel for the Meta AI mythology video ([how to add it](/docs/mythology#its-own-youtube-channel)), and `fact`, the Instagram page of the Meta AI fact video, which posts nowhere else ([how to add it](/docs/fact#its-own-instagram-page)). One run = one video = the same file to every account in that group; accounts never receive different videos. Current setup:

| Secret | Value | Account |
|---|---|---|
| YT_CLIENT_ID / YT_CLIENT_SECRET | the one OAuth client | all YouTube channels |
| YT_USER1_REFRESH_TOKEN | token minted while logged in as that channel | IExplainHinduism |
| YT_USER1_FOR | `story` | |
| YT_USER2_REFRESH_TOKEN | token minted while logged in as that channel | crocodile.explains |
| YT_USER2_FOR | `nlm` | |
| YT_USER3_REFRESH_TOKEN / YT_USER3_FOR | token / `stickman` | third channel (planned) |
| YT_USER4_CLIENT_ID / YT_USER4_CLIENT_SECRET / YT_USER4_REFRESH_TOKEN | its own Personal-mode client and token | VedaVibe |
| YT_USER4_FOR | `mythology` | the Meta AI mythology video only |
| IG_USER1_ID / IG_USER1_TOKEN | Instagram page | crocodile.explains |
| IG_USER1_FOR | `nlm` | |
| IG_USER2_ID / IG_USER2_TOKEN / IG_USER2_FOR | page / `story` | Pauranik Katha (planned) |
| IG_USER3_ID / IG_USER3_TOKEN / IG_USER3_FOR | page / `stickman` | daily fact challenge (`@daily.facts.challenge`) |
| IG_USER4_ID / IG_USER4_TOKEN | Instagram page | DailyWizs (`@tellingsomefact`) |
| IG_USER4_FOR | `fact` | the Meta AI fact video only |

How to verify: open any run > **Upload video / targets** job ("Detect upload accounts"). The log lists `upload accounts: youtube/user1, instagram/user1` for the accounts that will be used and `not for group 'nlm': instagram/user2` for skipped ones. The upload jobs that follow are named `youtube / user1`, `instagram / user1` ... so the run page shows exactly where the video went; the optional `*_NAME` label appears in each upload job's summary (never in job names or the detection log, which must stay free of secret values).

---

## 5. Run options

Actions tab > **Generate - NotebookLM fact short** > Run workflow.

| Input | Default | Values |
|---|---|---|
| genre | auto | science, technology, ai, space, physics, pokemon, ben10, mcu (auto = science, with a pop-culture one at most one short in four) |
| topic | empty | exact topic instead of the LLM pick |
| research_mode | fast | fast, deep |
| format | short | short = NotebookLM's own ~60 s vertical (fixed style, uploaded as it is); brief (~1 min), explainer (~2 min) and cinematic (Veo footage) are made 16:9 and re-framed to a 9:16 Short |
| style | custom | brief / explainer only; custom = `style_prompt` (empty = the stick-figure default `STICK_STYLE` in the workflow file); or auto, classic, whiteboard, kawaii, anime, watercolor, retro-print, heritage, paper-craft |
| style_prompt | empty | free text describing the look, used with style = custom |
| publish | true | false = skip the videos branch; uploads still run unless upload = off (artifact-only test: publish false AND upload off) |
| keep_notebook | false | true = keep notebook in NotebookLM |
| upload | auto | off = skip all uploads |
| yt_privacy | public | public, unlisted, private |
| trim_outro | true | false = keep the NotebookLM end card |

Change the wording:

- Closing line: `CTA_LINE` in `.github/workflows/generate-notebooklm-short.yml`
- Stick-figure look: `STICK_STYLE` in the same file (or pass `style_prompt` for one run); the 9:16 canvas (paper tone, marker font Kalam, highlighter colour, panel position) lives in `pipeline/notebooklm/reframe_vertical.py`, which also takes `--panel-width`, `--zoom` and `--aspect` to show the drawing larger at the cost of cropping its edges (two-panel scenes lose captions beyond about zoom 1.06)
- End card trim fallback seconds: `OUTRO_TRIM` in the same file
- Topic picker: `PROVIDER` in the same file; genres and the topic prompt in `pick_topic.py`; fallback list `topics.json`

---

## 6. Jobs

| Job | What it checks or does |
|---|---|
| Guard | scheduled runs only: skips everything unless a short that is due by now (`DUE_UTC`: 7:00 am / 9:00 am IST, counted per UTC day) is still missing, so the 30-minute slots keep trying until the short is published and do nothing afterwards |
| Precheck | at least one upload account (YouTube or Instagram) eligible for group `nlm`, otherwise the run cancels itself here, grey **Cancelled** with the reason in the summary (skipped for manual `upload=off` runs); token present and valid, NotebookLM quota (exhausted = same cancel, not a failure), deletes leftover notebooks whose title is a `topics.json` topic (the make job deletes its own notebook even when it fails, so leftovers are rare; one left by a killed run with an LLM topic is listed as KEEP and can be deleted by hand) |
| Make | topic (LLM, checked against `nlm.json` and the channel's own titles in `notes/told-nlm.txt` for repeats; `topics.json` without a key), research, video (daily Video Overview quota reached = run cancels itself, reason in the summary), trim, title/description, optional 9:16 re-frame, thumbnail, captions |
| Publish | copies to `videos` branch, updates `nlm.json` |
| Upload | calls `upload-video.yml` with group `nlm`: detects accounts, one job per account (`instagram / user1` ...); each upload is tried 3 times |
| Report | on failure opens (or comments on) one issue labelled `pipeline-failure` with the run link; the next good run closes it. Not run for a cancelled run: the expected stops above are not failures |

Schedule: shorts are due at 7:00 am and 9:00 am IST (mornings since 21 Dec, the hours with the most views over the month before; both fall in one NotebookLM quota day, which resets about 1:30 pm, and the account's few videos a day cover two). GitHub delays or drops cron slots on the hour / half hour, so every tick sits on :07 / :37 and the cron ticks every 30 minutes from 6:37 am to 9:07 pm (`7,37 1-15 * * *`; the dashboard's `/api/trigger` tries every 15 minutes for 2.5 hours after each due time). A tick only runs while a short that is due by then is missing, so the retries keep going until the short is published, the second short is never made before 9:00 am and a third short is never made. The due times can be moved by the [slot tuning](/docs/feedback#slot-tuning) (`--slots nlm` on the guard line): when the channel's videos do clearly better in another hour, that slot is tried there for 3 days and goes back to its configured time if that did not work.

### Upload an already made video (no NotebookLM quota)

If a run made and published the video but the upload failed or was skipped, do not use "Re-run all jobs" (that remakes the video and uses quota, and it runs the OLD workflow file).

- Open the `videos` branch > `nlm/README.md` and copy the folder name, e.g. `nlm/how-deepfakes-are-made-and-detected-5`
- Actions tab > **Upload - YouTube / Instagram** > Run workflow > paste the folder, video `reel.mp4`, group `nlm` (or `all` = every account, ignoring `_FOR`)
- One upload job per allowed account runs, nothing else

Same workflow for a story video: folder `videos/<slug>-<run>`, video `shorts.mp4`, group `story`.

---

## 7. Errors

A grey **Cancelled** run is not an error: the pipeline stopped itself for an expected reason (no upload account, quota used up) and wrote it under "Run stopped" in the run's summary. The next 30-minute slot tries again. Red runs are real problems:

| Log says | Do |
|---|---|
| secret NOTEBOOKLM_MASTER_TOKEN_JSON is not set | Section 1 |
| NotebookLM auth failed | Section 1 again, token expired |
| quota exhausted (run Cancelled) | wait for the reset time printed in the log |
| daily Video Overview quota reached (RateLimitError on CREATE_ARTIFACT) (run Cancelled) | the free account only gets a few videos per day; wait for the daily reset (about 1:30 pm IST) or use another throwaway account. The schedule already makes 2 videos per day, extra manual runs eat into this |
| `notebooklm generate video failed` with `GENERATION_FAILED` in the log | Google gave up on the video after two or three minutes (15, 20 and 22 Dec 2026). The run asks for the video once more in the same notebook (a `NotebookLM` warning on the run) and only fails when that fails too; the next 30-minute slot then starts over |
| research imported no sources | re-run, or pick another topic |
| no public URL for the video | private repo and tmpfiles.org down, re-run |
| Instagram upload skipped; not posting from a temporary host (warning) | the publish step failed or was skipped, so the video is not on the videos branch; fix the publish failure, the YouTube upload was not affected |
| Instagram rejected the video or the request - not retrying | the container ended in ERROR (e.g. `2207085`) or a 4xx; check the account in the Instagram app (restricted / suspended accounts fail like this) and the video URL |
| cannot tell how many videos went out today (guard warning, slot skipped) | GitHub's API did not answer; the next 30-minute slot retries, nothing to do |
| YouTube video is private | `yt_privacy` input or `YT_USERn_PRIVACY` secret set to private, or the channel's default upload visibility |
| account incomplete - skipped | one of the numbered secrets is missing |
| No upload account for workflow group (run Cancelled at Precheck) | no complete YouTube or Instagram account whose `*_FOR` includes that group (or is unset). Add the secrets from Section 2 / 3, or set `upload=off` for an artifact-only test |
| credentials rejected / Every upload account ... is rejected by its platform (run Cancelled at Precheck) | the precheck tries each account's token before any video is made. YouTube `invalid_grant` = refresh token revoked or expired (the old shared External project gave 7-day tokens; happened 29 Nov and 16 Dec to both channels, since then each channel runs on a Personal-mode project whose tokens do not expire): `python pipeline/renew_secrets.py --only youtube --yt-user N` mints a new one and pushes `YT_USERn_*`. Instagram code 190 = access token expired: generate a new long-lived token for `IG_USERn_TOKEN` (section 2.6; this should not happen while the extend job of **Maintain** (task `secrets`) runs green every morning: it swaps a Facebook-login user token for the connected Page token, which has no expiry date, and refreshes an Instagram-login token before its 60 days are up). Its watch job warns 14 days before an Instagram token or a GitHub / Vercel token runs out and flags any dead login the morning after ([Overview > Expiry reminders](/docs#expiry-reminders-before-a-login-dies)). When at least one account still works the run continues and only that account's upload fails |
| could not verify the credentials (warning) | Google / Meta did not answer the probe; the run goes ahead and the upload job finds out |
| Upload job shows "Waiting for pending jobs" and the run fails, or "Upload targets sanity" fails | a multi-line secret (usually NOTEBOOKLM_MASTER_TOKEN_JSON) made GitHub drop the upload matrix. Re-save it as one line (Section 1), then use the upload workflow above for that video |
| reel.mp4 not found on the videos branch | wrong folder name, copy it from `nlm/README.md` on the `videos` branch |
