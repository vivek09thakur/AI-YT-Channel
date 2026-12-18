# Story video

Pure-Python 2D animation engine (`.github/skills/folk-art-video/`) used by the **Generate - Story video (folk art)** action. Every frame is a function of the frame number,
drawn with Pillow in a flat Indian folk-art style; an LLM writes `story.py` per narration, the pipeline validates and renders it.
The workflow renders the 1080x1920 Short; the same story code also renders a 1920x1080 landscape video locally (`FOLK_ASPECT`).

```
engine/folk2d/      draw.py (canvas, camera, aspect, fonts)  world.py (skies, set pieces, fx)  cast.py (characters, poses, props)
                    animals.py  timeline.py (phrases.json lookup)
engine/render.py    frames "0-N" --story story.py --out frames --workers N     (errors -> previous frame, never aborts)
engine/audio/       audio.py (music + sfx stems from CUES/MUSIC)  mix.py  finish_audio.py  dsp.py  instruments.py
example/            story_ramayan.py = the exemplar the LLM copies; story_karna.py = original kit example
fonts/              Poppins-Bold.ttf (OFL), used on the runner
stories/<slug>/     generated: story.py meta.json phrases.json narration.json sheet.jpg tokens.json
```

## Pipeline (`pipeline/folk/`)

0. `pick_story.py` (auto mode: no topic / script given, or the daily schedule) reads `videos.json` from the `videos` branch,
   asks the LLM for the next story - always a self-contained episode a first-time viewer can follow (no saga continuation, no
   part / episode numbers, no teaser ending), from a tradition not used by the last two stories, with a curiosity-hook title -
   and writes the 95-135 word narration (45-60 s; on this channel 60-69 s Shorts kept a median 182 views and 80 s+ ones 99,
   so shorter wins; `work/script.txt`, `work/pick.json`). `theme` input steers it. When the Maintain workflow has written
   `notes/story.md` on the `videos` branch (see [Audience feedback](/docs/feedback)) the workflow downloads it and passes
   it as `--feedback`; the notes go into the same prompt as advice on subjects, angles and hooks, and the log says
   `audience notes: N lines, written DATE`. A subject
   that repeats or nearly repeats a published title (`pipeline/dedupe.py`: same slug, or 60 % of the meaningful title words
   shared) is rejected and the LLM is asked again.
   The workflow runs the same check against the index right after the slug is known (before any TTS / render minutes are
   spent, also for a hand-given topic) and once more against a fresh index just before publishing, so a story that is
   already on the channel is never posted twice; the run fails with `already on the channel: ...` and nothing is uploaded.
   The workflow then adds the `cta` line (default `Subscribe for a new story every day.`) as the last paragraph of the
   script, its own short closing scene, unless the script already asks for the subscribe: the channel turned 0.13 % of
   its viewers into subscribers, and a spoken ask is the one lever a Short has for that.
1. `tts.py` narration -> `phrases.py` splits it into <= 9-word phrases with frame timings -> `work/phrases.json`
2. `generate_folk.py` sends `prompt/CONTRACT_FOLK.md` + the example + the phrase brief to the LLM, parses `story.py`/`meta.json`,
   runs `check_story.py` and feeds the problems back (3 attempts, provider fallback via `generate_story.call_with_fallback`).
3. `check_story.py`: AST whitelist (only math/random/folk2d, no files/env/subprocess), then a subprocess with API keys scrubbed
   renders ~600 sampled frames in both aspects: shots join 0..total, every shot draws a character, no exceptions, no blank
   frames, unknown outfit/pose/prop/animal/cue names, CUES/MUSIC sanity, `stories/<slug>/sheet.jpg`. It also enforces the
   cast canon: a character the title or narration names (`--topic`, `FOLK_TOPIC`) must be drawn with its own outfit
   (`narasimha` not `bhairava`, `garuda` not `warrior`), so animal-headed gods get their real faces; the rules live in
   `engine/folk2d/cast.py` (`CANON`, `STRICT`, `SATISFIES`).
4. `render_folk.py --aspect shorts` (the workflow; `landscape` works locally): all frames on all cores -> stems -> mix -> `-14 LUFS` -> H.264 mp4 -> QA.
5. `captions.py` adds `description`, `hashtags`, `caption_youtube`, `caption_instagram` and `comment` to `meta.json` (LLM, falls back to the story
   description; the story's own tags first, then the folk-tale trending set from `pipeline/social.py`: `#shorts` + 14 on YouTube,
   `#reels` + 29 on Instagram; `comment` is one question to the viewers about the story plus the `cta` line, which the
   uploader posts as the channel's first comment under the video). The workflow then publishes to the `videos` branch and calls `upload-video.yml` with group `story`:
   `shorts.mp4` -> YouTube Short (title + ` | Indian Folk Tales #Shorts`, see [series tag](/docs#series-tag-and-owner-comment)) + Instagram Reel, the same file to every account whose
   `YT_USERn_FOR` / `IG_USERn_FOR` secret contains `story` (today: YT_USER1 IExplainHinduism, IG_USER2 Pauranik Katha;
   see [NotebookLM short, section 4](/docs/notebooklm#4-more-accounts)). The run page shows one `youtube / userN` / `instagram / userN` job per target.

Schedule: stories are due at 7:30 am and 3:30 pm IST. Every story is the 9:16 `shorts.mp4` (YouTube Short + Instagram Reel):
on this channel the 16:9 landscape uploads got a fraction of the Shorts' views, so the workflow no longer renders or uploads
one (manual runs included). GitHub delays or drops cron slots on the hour / half hour, so every
slot sits on :17 / :47 and the cron ticks every 30 minutes from 6:47 am to 9:17 pm (the dashboard's `/api/trigger` tries
every 15 minutes for 2.5 hours after each due time); a tick only runs while a story that is due by then is missing
(`DUE_UTC`, at most `DAILY_TARGET` = 2 a day, from `videos.json` on the `videos` branch) and the latest due time is
less than 2.5 hours old (the guard's `--window`; later than that the story is skipped for the day rather than posted in
the evening, where this channel's uploads flop), so the retries keep going
until the story is published, the second story is never made before its time and a third is never made. The picker and
both dedupe checks read `mythology.json` as well as `videos.json`, since the mythology shorts go to the same channel.
The due times
can be moved by the [slot tuning](/docs/feedback#slot-tuning) (`--slots story` on the guard line): when the channel's
videos do clearly better in another hour the slot is tried there for 3 days and goes back to the configured time if that
did not work. The story channel's midday upload, the 12:30 pm [Mythology video](/docs/mythology), is a separate workflow
and does not count here.

## Local use

```powershell
$env:PYTHONPATH = ".github/skills/folk-art-video/engine"
python pipeline/tts.py --script my_script.txt --voice en-US-ChristopherNeural --out work   # past scripts: videos branch, scripts/
python pipeline/folk/phrases.py --narration work/narration.json --out work/phrases.json
python pipeline/folk/check_story.py --story stories/x/story.py --phrases work/phrases.json --kit .github/skills/folk-art-video --sheet work/sheet.jpg --topic "video title"
python pipeline/folk/render_folk.py --story .github/skills/folk-art-video/stories/x --voice work/voice.wav --aspect shorts --out out
```

Env knobs: `FOLK_ASPECT` (shorts|landscape), `FOLK_SS` (supersampling, 2 = production, 1 = quick), `FOLK_PHRASES` (path),
`FOLK_LZ` (landscape world scale, 0.7), `FOLK_STRICT=1` (frame errors fatal), `FOLK_DEVANAGARI=1` (require a Devanagari-capable font).

Speed: about 0.25 s per frame per core at `FOLK_SS=2`; a 75 s video (2250 frames) takes ~9 min on 10 cores, ~25 min on a 4-core runner.
