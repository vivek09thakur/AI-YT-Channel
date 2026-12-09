# Fact reel (stock footage)

Autonomous GitHub Action (`.github/workflows/stock-reel.yml`) that produces a 50-70 s vertical explainer (1080x1920) twice a day with no human input and no NotebookLM: an LLM picks a fresh topic, writes the narration and the footage search terms, and [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) (pip package `mpt`, MIT) renders the reel from free parts: Edge TTS voice, Pixabay stock clips matched to the terms, word-by-word pop subtitles, background music. The reel is published to the `videos` branch and uploaded to every account tagged for group **`facts`**.

Look: real stock footage (nature, labs, cities, space renders), one clip per sentence or so, white bold word-by-word captions in the lower third, deep male narrator (`en-US-ChristopherNeural`), subscribe/follow line at the end. Made for the Crocodile Explains channel and its Instagram account, which the NotebookLM short used before.

It is fully separate from the other pipelines:

| | NotebookLM short | Fact reel |
|---|---|---|
| Workflow | `notebooklm-short.yml` | `stock-reel.yml` |
| Scripts | `pipeline/notebooklm/*.py` | `pipeline/stock/*.py` (+ `pick_topic.py` / `make_meta.py` from notebooklm, shared read-only) |
| Video engine | NotebookLM Video Overview (quota, master token) | `mpt` on the runner (no quota; Pixabay key + any LLM key) |
| Output on `videos` branch | `nlm/`, `nlm.json` | `stock/`, `stock.json`, `stock/index.html` |
| Upload group | `nlm` | `facts` |

Shared, read-only: `pipeline/published_today.py`, `pipeline/precheck.py`, the LLM client from `pipeline/generate_story.py`, the topic picker and caption builder from `pipeline/notebooklm/`.

## Setup (3 secrets)

1. **PIXABAY_API_KEY** – free. Log in at pixabay.com, open [pixabay.com/api/docs](https://pixabay.com/api/docs/#api_search_images): the key is shown in the `key (required)` row of the parameters table (it is created automatically per account). Repo > Settings > Secrets and variables > Actions > New repository secret. Pexels works too: add `PEXELS_API_KEY` and set `FOOTAGE: pexels` at the top of the workflow file.
2. **One LLM key** – `GEMINI_API_KEY` (free at [aistudio.google.com/apikey](https://aistudio.google.com/apikey)) or any provider from the [overview](/docs#generation); the story workflow already needs one, so it is probably set.
3. **Tag the accounts** – the reel only goes to accounts whose `YT_USERn_FOR` / `IG_USERn_FOR` secret lists `facts`. For the Crocodile Explains channel and its Instagram account that means editing the existing secrets:

```
YT_USER2_FOR = facts
IG_USER1_FOR = facts
```

Use `nlm,facts` instead to keep the NotebookLM short posting there as well. With plain `facts` the NotebookLM workflow finds no account for group `nlm` and cancels itself each slot (grey, reason in the summary, no video made) until its own accounts are added.

Until an account is tagged, the workflow is **paused**: the pre-run check cancels every scheduled run, and the dashboard's `/api/trigger` skips it (`pausedUntilAccount: true` in `dashboard/src/lib/model.ts`); the pause lifts by itself once the secret is changed. Manual runs with `upload=off` work at any time.

## Schedule and guard

Crons every 30 minutes on :12 / :42 from 8:42 to 11:12 am and from 4:42 to 6:12 pm IST (GitHub delays or drops slots on the hour / half hour; the dashboard's `/api/trigger` tries every 15 minutes in its 7-11 am / 3-6 pm windows). Each slot first runs `published_today.py --index stock.json --max 2 --due "03:00 11:00"`: it does work only while a reel that is due by then (8:30 am / 4:30 pm IST) is missing, so the workflow keeps trying every half hour until the reel is published, the second reel is never made early and the day never exceeds two reels. It also counts today's runs whose **Script + stock footage reel** job succeeded, so a reel that was made but never indexed still counts. Failures open/comment one issue via `report-failure.yml`.

YouTube quota: every upload costs 1,600 of the Google Cloud project's 10,000 daily units, shared by every channel that uses the same OAuth client. Two reels plus two story videos a day is 4 uploads; there is room for 2 more before uploads start failing with `quotaExceeded`.

## Run it by hand

Actions > **Fact reel (stock footage)** > Run workflow:

- `genre` – `auto` (the LLM rotates science, technology, ai, space, physics) or one of them
- `topic` – exact topic instead of the pick, e.g. `Why ice floats on water`
- `voice` – Edge TTS narrator (default `en-US-ChristopherNeural`)
- `publish` – off = artifact only (`stock-reel`, 30 days)
- `upload` – `auto` (every account tagged `facts`) or `off`
- `yt_privacy` – `public` / `unlisted` / `private`
- `auto` – leave off; the dashboard trigger sets it so the daily guard applies

A first test: `publish=true`, `upload=off` makes and indexes a reel without posting it; then **Upload video** with `folder=stock/<slug>-<run>`, `group=facts` posts it.

## Pipeline

1. **guard** – daily target check on `stock.json`.
2. **precheck** – at least one upload account for group `facts` (else the run cancels itself; skipped for `upload=off`), Pixabay key accepted (one test search), LLM key probe, Actions minutes, Edge TTS probe (`pipeline/precheck.py`).
3. **make** (`Script + stock footage reel`, Python 3.11, ~12-20 min)
   - `pick_topic.py --used used.json` – `used.json` is `stock.json` + `nlm.json`, so nothing already posted to the channel by the NotebookLM short is picked again.
   - `pipeline/stock/write_script.py` – one JSON answer from the LLM: `script` (about 130 words: hook question, step-by-step answer with one concrete number or comparison, takeaway, the exact CTA line last), `terms` (8-10 filmable search phrases in script order), `title`, `description`, `hashtags`. Checked and retried up to 3 times; writes `work/script.txt`, `work/terms.txt`, `work/ask.json`.
   - `pipeline/stock/render.py` – writes a `config.toml` for `mpt` under `$RUNNER_TEMP/mpt` (footage key from the secret; deleted afterwards), runs `mpt cli --video-script ... --video-terms ...` (9:16, sequential clips of 4 s, Edge voice, random bundled music at 20 %, BeVietnamPro-Bold 64 px word-by-word captions with the pop animation), copies `final-1.mp4` to `final/reel.mp4` plus `subtitle.srt`.
   - thumbnail (`ffmpeg`), `make_meta.py` (title, description, hashtags, `caption_youtube.txt` / `caption_instagram.txt`), artifact `stock-reel`.
4. **publish** – `pipeline/stock/publish_stock.py` copies `reel.mp4`, `thumb.jpg`, `meta.json`, `subtitle.srt` to `stock/<slug>-<run>/` on the `videos` branch and rebuilds `stock.json`, `stock/index.html`, `stock/README.md`.
5. **upload** – reusable `upload-video.yml` with `group: facts`.
6. **report** – `report-failure.yml`.

## Local checks

```
python -m venv .venv && .venv\Scripts\activate            # Python 3.11+
pip install -r pipeline/stock/requirements.txt
set PIXABAY_API_KEY=...   set GEMINI_API_KEY=...
python pipeline/stock/render.py --probe
python pipeline/stock/write_script.py --topic "Why ice floats on water" --genre science --cta "If you learned something new, support us by subscribing to the channel and following us for more." --out work
python pipeline/stock/render.py --script work/script.txt --terms work/terms.txt --out final/reel.mp4 --home %TEMP%\mpt
```

`render.py` needs `ffmpeg` on PATH. Behind a TLS-inspecting proxy, Edge TTS and Pixabay downloads fail with certificate errors until the proxy's root certificate is appended to the venv's `certifi/cacert.pem`; GitHub's runners are not affected.

## Errors

| Symptom | Cause / fix |
|---|---|
| precheck: `secret PIXABAY_API_KEY is not set` / `pixabay rejected the key` | add or fix the secret (section Setup) |
| precheck cancels: no upload account for group facts | tag an account: `YT_USERn_FOR` / `IG_USERn_FOR` includes `facts` |
| make: `no usable script after 3 attempts` | the model kept breaking the format; the next slot retries, or run by hand with a `topic` |
| make: `mpt exit 1, stage materials` | Pixabay found too few clips for the terms (rare: the LLM gave abstract phrases); the next slot retries with a new script |
| make: `mpt exit 1, stage audio` | Edge TTS hiccup; retried by the next slot |
| upload: `quotaExceeded` | the Google project's 10,000 YouTube units for the day are used up; resets at 1:30 pm IST |
