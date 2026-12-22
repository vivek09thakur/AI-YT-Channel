# Fact video

GitHub Action (`.github/workflows/generate-fact-video.yml`) that makes a 60-75 s Kurzgesagt-style flat-vector explainer on a "why / how" fandom fact (Ben 10, Pokemon, MCU) as a 1080x1920 Reel (the local script can also render 1920x1080), and uploads it to **its own Instagram page**: every Instagram account tagged for group **`fact`** (the page is DailyWizs, `@tellingsomefact`) and nowhere else. Until 20 Dec it went to the fact channel together with the NotebookLM short (see [Its own Instagram page](#its-own-instagram-page)). Its sibling for the story channel is the [Mythology video](/docs/mythology); both run on the same Meta AI session and neither touches the existing daily workflows. It needs no LLM API key: the planning prompts of the vendored [video-skill](https://github.com/pronovahq/video-skill) (`.github/skills/video-skill/`, MIT) are answered by **Meta AI** through a temporary OpenAI-compatible endpoint that the run starts on its own runner (`pipeline/metaai/server.py`: a headless Chrome logged in to meta.ai with your session cookies). Voice is free edge-tts (`en-US-ChristopherNeural`, deep male, by default), frames are rendered by Playwright Chromium and muxed by ffmpeg.

Look: dark gradient backgrounds (space, warm, ocean or nature palette chosen per topic), one flat SVG illustration per scene with a few bold Poppins labels, word-timed white captions in a dark pill at the bottom (the spoken word in the accent colour), every scene animated (ease-in reveals, drift, orbit, pulse, a slow push-in), subscribe CTA at the end.

| | NotebookLM short | Fact video | Mythology video |
|---|---|---|---|
| Workflow | `generate-notebooklm-short.yml` | `generate-fact-video.yml` | `generate-mythology-video.yml` |
| Scripts | `pipeline/notebooklm/*.py` | `pipeline/explainer/*.py`, `pipeline/metaai/server.py` | `pipeline/mythology/*.py`, `pipeline/metaai/server.py` |
| Model | NotebookLM | Meta AI session cookies, no key | Meta AI session cookies, no key |
| Output on `videos` branch | `nlm/`, `nlm.json` | `explainer/`, `explainer.json`, `explainer/README.md` | `mythology/`, `mythology.json`, `mythology/README.md` |
| Upload group (channel) | `nlm` (fact) | `fact` (own Instagram page only) | `story` (Instagram) + `mythology` (own YouTube channel) |

Shared, read-only: `pipeline/upload_accounts.py`, `upload-video.yml`, the `report-failure` action, the Poppins font from `.github/skills/folk-art-video/fonts/`.

## Secrets

Secret | Where it comes from
---|---
`META_AI_DATR` | log in at [meta.ai](https://www.meta.ai) in a desktop browser, open DevTools > Application > Cookies > `https://www.meta.ai`, copy the value of `datr`
`META_AI_ECTO_1_SESS` | same place, cookie `ecto_1_sess`
`META_AI_ABRA_SESS` | optional, cookie `abra_sess` when it exists

These are the same names as `.env` of the local MetaAI-Endpoint project, so the values can be copied from there. They are session cookies: they stop working when you log out of meta.ai in that browser or after some weeks. When a run says `logged-out page` or `Meta AI cookies expired`, renew them in one command on your PC (a browser window opens, you log in, the three secrets are pushed with `gh` and the Meta AI check tests them; nothing to copy):

```bash
python pipeline/renew_secrets.py --only meta
```

Or copy fresh values into the two secrets by hand as above and rerun. Whitespace or quotes around a pasted value are stripped.

Meta AI is unofficial automation of the meta.ai website: there is no SLA, the page can change, and Meta may rate-limit or sign out the session. Keep it for this low-volume workflow and keep an LLM key for the daily workflows.

## Smoke test first

Actions > **Maintain** > Run workflow with `task` = check-metaai (about 3 min). It installs the endpoint on a runner, checks the cookies (`server.py --check`), starts the endpoint, sends one chat completion through the HTTP API and prints the reply and timing in the run summary. Run it after adding or refreshing the cookie secrets and before the first fact or mythology run; it costs no quota and uploads nothing.

If it fails, the summary says which stage: cookies rejected (copy them again), logged-out page (session expired), browser could not start (runner image problem, rerun), or no reply in time (meta.ai slow or blocking the runner's IP; rerun once, then try later).

## Run it by hand

Actions > **Generate - Fact video (Meta AI)** > Run workflow:

- `topic` - a question such as "Why doesn't the Moon fall to Earth?"; empty = Meta AI picks a fresh beginner-friendly "why / how" question that is not already in `explainer.json`. The pick is checked twice: by `pipeline/dedupe.py` against every earlier topic and title (60 % of the meaningful words shared, or a short line contained in a longer one) and, when that passes, by one more Meta AI question asking whether it is an earlier question asked in different words (an answer only counts when it quotes a real earlier line). A repeat is sent back with the clashing title and a new question is asked for, up to three times
- `genre` - lane for that automatic pick: `fandom` (default, and what the schedule uses) makes every pick a franchise one (Ben 10, Pokemon, MCU weighted 3 : 2 : 1, never the franchise that went out last); `auto` makes a science fact (physics and the mechanics of everyday things first, as a "Why ..." question in Title Case) and a pop-culture one at most one video in four, reading the newest entries of `explainer.json` (a Pokemon / Ben 10 / MCU fact only when the three newest entries are all science; the franchise is random and never the one that went out last); `science`, `pokemon`, `ben10` or `mcu` force a lane. Pop-culture topics are "why / how" questions fans ask, answered only from the official games, films and series, nothing from the last six months. The genre is saved in `explainer.json` and picks the hashtag set (`pipeline/social.py`)
- `voice` - Christopher by default; Eric, Thomas, Ryan, Andrew, Guy, Prabhat
- `upload` - `auto` = every Instagram page tagged `fact`, nothing else; `off` = publish to the `videos` branch only

Scheduled once a day, due 6:30 am IST, so the reel is on the page about 7:00 am (every post goes out in the morning since 21 Dec, see the [Overview](/docs); the fact channel's best reels on Instagram went out between 6:50 and 7:30 am). While no Instagram page is tagged `fact` the scheduled slots make nothing: the guard job asks for the page first and the run ends there, green and a few seconds long. The cron ticks every 30 minutes from 6:52 am to 9:22 pm (`22,52 1-15 * * *`; on :22 / :52 so its pushes stay clear of the NotebookLM slots' :07 / :37 and the story slots' :17 / :47; the mythology video shares the minutes but posts to the other channel); a guard job (`pipeline/published_today.py --slots fact` on `explainer.json`, target 1) lets a tick work only while the day's video is due and still missing, so a dropped or failed tick is picked up by the next one, nothing runs before the due time and a second video is never made. The [slot tuning](/docs/feedback#slot-tuning) judges hours by YouTube views, where this video does not post, so the due time stays at 6:30 am; the guard log says which time applies. The dashboard's `/api/trigger` starts the same run every 15 minutes for 2.5 hours after the due time when GitHub's cron does not (on 14 Dec the single cron slot it had before never fired, and nothing retried it that day). A run that fails on every try is reported by the failure issue. It does not count against the NotebookLM short's guard. Every run first downloads the earlier topics and titles (newest first) to avoid and, once the Maintain workflow has written it, `notes/nlm.md` from the `videos` branch (see [Audience feedback](/docs/feedback)): Meta AI gets those notes while choosing the topic, its length and its hook. To pause it, comment out the `schedule:` block at the top of `generate-fact-video.yml`.

## Pipeline

1. **precheck** - the two cookie secrets exist; at least one Instagram page tagged `fact` (`upload_accounts.py require --group fact --platforms instagram`; the run cancels itself, grey, with the reason in the summary when there is none; skipped for `upload=off`).
2. **make** (about 20 min)
   - installs `pipeline/requirements.txt`, `metaai-sdk`, Playwright Chromium and `agent-browser` (the headless browser the SDK drives), plus ffmpeg
   - `server.py --check` proves the cookies, then the endpoint starts on `127.0.0.1:8011` and must answer `READY` before anything else runs
   - `make_video.py` follows the skill's phases through Meta AI JSON mode with validation and retries: topic pick (when empty; science or pop-culture lane, see `genre` above), 1.5 word-for-word script (6-8 scenes, 150-185 words for 60-75 s, hook question, Title Case title, outro ends with the subscribe line), 2 storyboard (one idea per scene, labels, motion), 3 design (palette + one SVG per scene), 4 review. Each phase is cached as `phaseN_*.json`, so a rerun on the same folder does not ask again
   - edge-tts narrates each scene with word timings (`pipeline/speech.py`); scene lengths come from the recorded audio (`timing.json`, which also keeps each word's time in the final audio)
   - Playwright Chromium renders `stage.html` frame by frame at 30 fps (captions follow the words: three or four at a time, the spoken one in the accent colour; the whole stage pushes in slowly so no stretch of a scene is a frozen frame), ffmpeg muxes with the voice, `thumb.jpg` is a poster made by `pipeline/thumbnail.py` from a 2x shot of the hook drawing without its labels (the drawing re-fitted under the title, which sits on highlighter blocks in the palette's accent colour), `meta.json` carries title, the script's 5-6 word `one_liner` as the caption with `#shorts` + 14 trending tags for YouTube and `#reels` + 29 for Instagram (`pipeline/social.py`; a local landscape render gets the tags without `#shorts`/`#reels`), hashtags and category for the uploader
   - artifacts: `fact-final` (`final.mp4`, `thumb.jpg`, `meta.json`, `script.md`) and `fact-package` (storyboard, design spec, SVGs, `PROGRESS.md`, endpoint log for debugging)
   - the endpoint is stopped even when a step fails
3. **publish** - `publish_explainer.py` copies the files to `explainer/<slug>-<run>/` on the `videos` branch and rebuilds `explainer.json` and `explainer/README.md` (3 push retries).
4. **upload** - `upload-video.yml` with group `fact` and `platforms: instagram`: a Reel on the video's own page, nothing on YouTube and nothing on the fact channel. To re-post by hand use **Upload - YouTube / Instagram** with folder `explainer/<slug>-<run>`, video `final.mp4`, group `fact`.
5. **report** - failure opens or comments the `pipeline-failure` issue, success closes it.

## Its own Instagram page

Since 20 Dec the video posts to an Instagram page of its own and nowhere else: not on YouTube and not on the fact
channel's Instagram, which keep the two NotebookLM Shorts a day. The page is **DailyWizs** (`@tellingsomefact`),
stored as `IG_USER4` since 20 Dec (1 and 2 are the two older pages, 3 is the planned stickman page on the Board). It
was added like any other page ([NotebookLM short](/docs/notebooklm#2-instagram-upload-optional), sections 2.1, 2.4
and 2.6), with `fact` as its group:

```
IG_USER4_ID = numeric id of the professional account
IG_USER4_TOKEN = long-lived access token
IG_USER4_FOR = fact
IG_USER4_NAME = DailyWizs
```

Without such a page the workflow is paused: the scheduled slots end in the guard job without making anything, the
dashboard shows the tile as Paused and its trigger leaves the workflow alone. How it works:

- `fact` is an opt-in group: only a page whose `IG_USERn_FOR` names it counts. A page added without `IG_USERn_FOR`
  takes every other workflow's uploads and not this video, so do not leave the secret out.
- Every topic is a fandom one (`--genre fandom`: Ben 10, Pokemon and MCU, weighted 3 : 2 : 1, never the same franchise
  two days running). That is what the fact channel's reels were watched for on Instagram: of its 40 reels up to
  18 Dec the 4 fandom ones had a median of 35 likes (the two Ben 10 Omnitrix reels 80 and 56, Pikachu 14, Captain
  America's shield 1) against 2 for the 36 science ones, almost half of all likes from a tenth of the reels. Likes,
  because the tokens of that time could not read views.
- A page whose token is rejected stops the run in the precheck (grey, reason in the summary); the secrets task of
  the Maintain workflow keeps Instagram tokens alive and reports the ones that expire.
- The audience notes stay `notes/nlm.md` (hook and length) and the earlier topics `explainer.json`: an Instagram page
  has no numbers the notes or the slot tuning read today.
- On the dashboard the Board draws the workflow in a lane of its own with a `fact` pill: "No Instagram account" until
  the secrets exist, the page afterwards. Record the page in the `DASHBOARD_ACCOUNTS` variable,
  `"IG_USER4": {"name": "DailyWizs", "for": ["fact"]}`: the trigger only starts a paused workflow for an account whose
  group it knows ([Dashboard](/docs/dashboard#how-accounts-map-to-secrets)).

To send the video to the fact channel again, change `group` and `platforms` of the upload job in
`generate-fact-video.yml` (and the group in its precheck and guard).

## Run or re-render locally

```bash
pip install -r pipeline/requirements.txt -r pipeline/metaai/requirements.txt playwright
playwright install chromium
npm install -g agent-browser@0.45.0 && agent-browser install --with-deps   # Linux; Windows needs no --with-deps
export META_AI_DATR=... META_AI_ECTO_1_SESS=...                             # never commit these
python pipeline/metaai/server.py --check                                    # cookies ok?
python pipeline/metaai/server.py --port 8011 &                              # endpoint
python pipeline/explainer/make_video.py --topic "Why is the sky blue?" --format short --out work/sky
```

Options: `--format landscape`, `--voice en-US-EricNeural`, `--no-render` (phases, audio and meta only), `--fresh` (ignore cached phases), `--avoid file.txt` (one earlier title per line, used by the topic picker). A folder that already holds `phase1_script.json` ... `phase4_review.json`, `scenes/*.svg` and `audio/s*.mp3` renders with zero Meta AI calls, which is the quickest way to test rendering changes.

Behind a corporate TLS proxy (Zscaler and the like) the Linux browser cannot open meta.ai's WebSocket and every reply times out; point `AGENT_BROWSER_CA_CERT` at the proxy's root certificate before starting the endpoint (needs `certutil` from `libnss3-tools`). GitHub-hosted runners do not need this.
