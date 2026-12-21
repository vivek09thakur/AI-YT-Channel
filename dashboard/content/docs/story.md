# Story video

Pure-Python 2D animation engine (`.github/skills/folk-art-video/`) used by the **Generate - Story video (folk art)** action. Every frame is a function of the frame number,
drawn with Pillow in a flat Indian folk-art style; an LLM writes `story.py` per narration, the pipeline validates and renders it.
The workflow renders the 1080x1920 Short; the same story code also renders a 1920x1080 landscape video locally (`FOLK_ASPECT`).

```
engine/folk2d/      draw.py (canvas, camera, aspect, fonts)  world.py (skies, set pieces, fx)  cast.py (characters, poses, props)
                    animals.py  timeline.py (phrases.json lookup)  fit.py (portrait fill: every shot zoomed in on its cast)
engine/render.py    frames "0-N" --story story.py --out frames --workers N     (errors -> previous frame, never aborts)
engine/audio/       audio.py (music + sfx stems from CUES/MUSIC)  mix.py  finish_audio.py  dsp.py  instruments.py
example/            story_ramayan.py = the exemplar the LLM copies; story_karna.py = original kit example
fonts/              Poppins-Bold.ttf (OFL), used on the runner
stories/<slug>/     generated: story.py meta.json phrases.json narration.json sheet.jpg tokens.json
```

## What changed on 19 Dec and why

From 11 to 16 Dec every folk-art Short (nine of them) got about 1,000 views from the Shorts feed (940 to 1,130) and
none grew past that: the feed showed each one to a test audience and did not widen it. Half the viewers were gone
between second 5 and 10, the average viewer watched 26 to 62 %, and 1,000 views brought no subscriber. From 17 Dec the
feed stopped handing out even the test audience (837, 621, 146, then 7 to 136 views a Short). The code had not changed
in between, the uploads were public and Shorts-eligible, so the channel was posting more than its Shorts held: three
uploads a day, fourteen stories told two or three times within a month. Since 19 Dec the channel's third upload, the
Meta AI [Mythology video](/docs/mythology), no longer goes to this channel (a median of 13 views against 284 for the folk-art stories; since 20 Dec it posts to Instagram and to a YouTube channel of its own, VedaVibe), and
the two folk-art Shorts a day changed:

- **never a story that is on the channel**, whichever workflow or hand uploaded it and however it was worded (step 0);
- **the hook in the first two seconds**: the first sentence has at most 8 words and states the strangest fact of the
  story, the voice starts at 0.15 s instead of 0.6 s, and the first shot shows that fact from frame 0 (step 2);
- **35 to 45 seconds** (70 to 85 words) instead of 45 to 60, with a new picture every 3 to 5 seconds;
- **the figures fill the frame**: the renderer zooms every shot in on its cast (`engine/folk2d/fit.py`, below).

On 21 Dec the analytics report started to show, per video, how many of the plays went past the first frame
("Chose to view", Studio's "Viewed vs swiped away"). On this channel it was 38 % on a typical Short: six in ten of the
people the feed showed a story to swiped it away on its first frame, and of those who stayed, half left between second
4 and 10. The first frame was a small standing figure on a dark sky with no words yet, and the seconds after it one
pose held under a label. So the **first 10 seconds** changed again (steps 2 to 4):

- **the first frame is complete**: the hook caption stands on frame 0 (it used to wait for the voice), the pop title
  of shot 1 has to be there at full size, and no flash is drawn over the first frames;
- **shot 1 is a close-up**: a shot of the opening that holds one figure in place is framed on its head and chest, the
  face about twice as tall as before, and close and full framing alternate from cut to cut;
- **something happens every 2 to 3 seconds**: four shots start in the first 10 seconds and the figures never hold
  still for 3 seconds (a new pose, expression or prop, a figure entering or moving, or a cut).

None of this guarantees reach: whether a Short is shown beyond its test audience is YouTube's decision, made on how
many viewers stay. Judge the change on **% watched** and on **views per Short over a week** in the
[analytics report](/docs/feedback), not on a single upload.

## Pipeline (`pipeline/folk/`)

0. `pick_story.py` (auto mode: no topic / script given, or the daily schedule) reads what is on the channel: `videos.json`
   and `mythology.json` from the `videos` branch (what the two pipelines published lately) and `notes/told-story.txt`,
   the title of every upload on the channel, which the Maintain workflow writes from the YouTube API
   (`pipeline/told.py`; the indexes forget a story after two weeks and never held the manual uploads). It asks the LLM
   for the next story - always a self-contained episode a first-time viewer can follow (no saga continuation, no
   part / episode numbers, no teaser ending), from a tradition not used by the last two stories, with a curiosity-hook title -
   and writes the 70-85 word narration (35-45 s with the spoken subscribe line and the end card; `work/script.txt`,
   `work/pick.json`). The first sentence is the hook: 4 to 8 words, no "...", no scene-setting opening ("Once", "In the
   kingdom of"); a script that misses the word budget or the hook is sent back. `theme` input steers it. When the
   Maintain workflow has written
   `notes/story.md` on the `videos` branch (see [Audience feedback](/docs/feedback)) the workflow downloads it and passes
   it as `--feedback`; the notes go into the same prompt as advice on subjects, angles and hooks, and the log says
   `audience notes: N lines, written DATE`. A subject
   that repeats or nearly repeats a title on the channel (`pipeline/dedupe.py`: same slug, or 60 % of the meaningful title words
   shared) is rejected and the LLM is asked again. Word overlap misses a story told in other words ("Why Garuda Stole the
   Amrita" / "... the Nectar of Immortality"), so a pick that passes is put to the LLM once more with the whole list
   ("is this one of these, told in other words?"); a yes that names a line really on the list sends the pick back too.
   The workflow runs the word check against the indexes and the channel's titles right after the slug is known (before any TTS / render minutes are
   spent, also for a hand-given topic) and once more against a fresh index just before publishing, so a story that is
   already on the channel is never posted twice; the run fails with `already on the channel: ...` and nothing is uploaded.
   The workflow then adds the `cta` line (default `Subscribe for a new story every day.`) as the last paragraph of the
   script, its own short closing scene, unless the script already asks for the subscribe: the channel turned 0.13 % of
   its viewers into subscribers, and a spoken ask is the one lever a Short has for that.
1. `tts.py --lead-in 0.15` narration (the first word at 0.15 s) -> `phrases.py` splits it into <= 9-word phrases with frame timings -> `work/phrases.json`
2. `generate_folk.py` sends `prompt/CONTRACT_FOLK.md` + the example + the phrase brief to the LLM, parses `story.py`/`meta.json`,
   runs `check_story.py` and feeds the problems back (4 attempts, provider fallback via `generate_story.call_with_fallback`).
   The contract asks for 8 to 11 shots, none longer than 6 seconds, and a cast that stands together so the fill can
   zoom in on it. Its section "The first 10 seconds" asks for a first frame that already shows the hook complete (the
   main character alone and in the act, the pop title on frame 0), shots that alternate one figure and a group, four
   shots in the first 10 seconds, and a change in the figures at every phrase: show what the words say instead of
   labelling it.
3. `check_story.py`: AST whitelist (only math/random/folk2d, no files/env/subprocess), then a subprocess with API keys scrubbed
   renders ~600 sampled frames in both aspects, the portrait ones with the fill as the renderer draws them: shots join 0..total, every shot draws a character, no exceptions, no blank
   frames, unknown outfit/pose/prop/animal/cue names, CUES/MUSIC sanity, `stories/<slug>/sheet.jpg`. It also enforces the
   cast canon: a character the title or narration names (`--topic`, `FOLK_TOPIC`) must be drawn with its own outfit
   (`narasimha` not `bhairava`, `garuda` not `warrior`), so animal-headed gods get their real faces; the rules live in
   `engine/folk2d/cast.py` (`CANON`, `STRICT`, `SATISFIES`).
   **The opening rules** (portrait pass, first 10 seconds): a title on frame 0; four shots starting inside them; no
   stretch longer than 3 seconds in which nothing about the figures changes (a cut, a pose / expression / prop, a
   figure entering, leaving or moving; a title, sparks or the camera alone do not count). They never cost the day's
   video: while a story has real problems the LLM hears about those alone, the opening rules are sent back only once
   a story renders, that story is kept, and it goes out, with a `Story opening` warning on the run, when the attempts
   run out or the livelier version breaks something. `check_story.py --soft-pacing` reports them as warnings.
4. `render_folk.py --aspect shorts` (the workflow; `landscape` works locally): all frames on all cores -> stems -> mix -> `-14 LUFS` -> H.264 mp4 -> QA.
   **Portrait fill** (`engine/folk2d/fit.py`): the stories compose with the figures at about a third of the frame height.
   Before a shot is drawn its frames run once in a dry pass that draws nothing and records where every main-plane
   character and animal lands; the shot then gets one zoom (up to 1.5x) and shift on top of the story's own camera so
   the cast fills the room between the caption plate and the strip the Shorts player covers with its own text. The
   zoomed window always lies inside the frame the story composed, so nothing is revealed and no figure that was in
   frame is cut; a shot whose cast already spans the frame (or walks in from outside it) stays as it is. Over the 55
   stories in the repository the tallest figure of a frame grows from a median 48 % to 56 % of the frame height, two
   shots in three are zoomed, none of 15,000 measured figures is cut. `FOLK_FILL=1` turns it off; landscape is untouched.
   **Close-ups**: a standing figure fills that room at about 1.15x, with a face of 7 % of the frame height. A shot that
   starts in the first 10 seconds and holds one figure whose head stays in place is therefore framed on the head
   instead: the head box (crown and halo included) gets 45 % of the frame height, up to 2.5x, the top of the figure
   just under the caption plate, the legs out of the picture, and a screen title moves under the head. The shot after
   a close-up keeps the full-figure fit, so the opening alternates; two figures in a frame, a figure that walks, and
   every shot after second 10 are never close-ups. Over the 59 stories in the repository 26 open on a close-up (zoom
   1.3x to 2.5x, median 2.2x). `FOLK_CLOSE=1` turns them off. The renderer also puts the first caption on frame 0 and
   draws no flash in the first 12 frames.
5. `captions.py` adds `description`, `hashtags`, `caption_youtube`, `caption_instagram` and `comment` to `meta.json` (LLM, falls back to the story
   description; the story's own tags first, then the folk-tale trending set from `pipeline/social.py`: `#shorts` + 14 on YouTube,
   `#reels` + 29 on Instagram; `comment` is one question to the viewers about the story plus the `cta` line, which the
   uploader posts as the channel's first comment under the video). The workflow then publishes to the `videos` branch and calls `upload-video.yml` with group `story`:
   `shorts.mp4` -> YouTube Short (title + ` | Indian Folk Tales #Shorts`, see [series tag](/docs#series-tag-and-owner-comment)) + Instagram Reel, the same file to every account whose
   `YT_USERn_FOR` / `IG_USERn_FOR` secret contains `story` (today: YT_USER1 IExplainHinduism, IG_USER2 Pauranik Katha;
   see [NotebookLM short, section 4](/docs/notebooklm#4-more-accounts)). The run page shows one `youtube / userN` / `instagram / userN` job per target.

Schedule: stories are due at 7:30 am and 9:30 am IST (mornings since 21 Dec: over the month before, this channel's Shorts posted from 7 to 8 am had a median of 931 views against 604 for 3 to 4 pm and 16 after 5 pm; see the [Overview](/docs)). Every story is the 9:16 `shorts.mp4` (YouTube Short + Instagram Reel):
on this channel the 16:9 landscape uploads got a fraction of the Shorts' views, so the workflow no longer renders or uploads
one (manual runs included). GitHub delays or drops cron slots on the hour / half hour, so every
slot sits on :17 / :47 and the cron ticks every 30 minutes from 6:47 am to 9:17 pm (the dashboard's `/api/trigger` tries
every 15 minutes for 2.5 hours after each due time); a tick only runs while a story that is due by then is missing
(`DUE_UTC`, at most `DAILY_TARGET` = 2 a day, from `videos.json` on the `videos` branch) and the latest due time is
less than 2.5 hours old (the guard's `--window`; later than that the story is skipped for the day rather than posted hours away from its slot), so the retries keep going
until the story is published, the second story is never made before its time and a third is never made. The picker and
both dedupe checks read `mythology.json` and `notes/told-story.txt` as well as `videos.json`, since everything on the channel counts.
The due times
can be moved by the [slot tuning](/docs/feedback#slot-tuning) (`--slots story` on the guard line): when the channel's
videos do clearly better in another hour the slot is tried there for 3 days and goes back to the configured time if that
did not work. A `notes/slots.json` written for other configured due times (`DAILY_TARGET` / `DUE_UTC` changed since) is
ignored by the guard and the dashboard until the tuner has rewritten it. The [Mythology video](/docs/mythology), the channel's midday
upload until 19 Dec, now posts to Instagram and to a YouTube channel of its own (VedaVibe), never here; its stories still count as told, so the two workflows do not repeat
each other on the shared Instagram account.

## Local use

```powershell
$env:PYTHONPATH = ".github/skills/folk-art-video/engine"
python pipeline/tts.py --script my_script.txt --voice en-US-ChristopherNeural --out work   # past scripts: videos branch, scripts/
python pipeline/folk/phrases.py --narration work/narration.json --out work/phrases.json
python pipeline/folk/check_story.py --story stories/x/story.py --phrases work/phrases.json --kit .github/skills/folk-art-video --sheet work/sheet.jpg --topic "video title"
python pipeline/folk/render_folk.py --story .github/skills/folk-art-video/stories/x --voice work/voice.wav --aspect shorts --out out
```

Env knobs: `FOLK_ASPECT` (shorts|landscape), `FOLK_SS` (supersampling, 2 = production, 1 = quick), `FOLK_PHRASES` (path),
`FOLK_LZ` (landscape world scale, 0.7), `FOLK_FILL` (largest portrait zoom on the cast, 1.5; 1 = off), `FOLK_CLOSE` (largest zoom of an opening close-up, 2.5; 1 = off), `FOLK_STRICT=1` (frame errors fatal), `FOLK_DEVANAGARI=1` (require a Devanagari-capable font).

Speed: about 0.25 s per frame per core at `FOLK_SS=2`; a 40 s video (1200 frames) takes ~5 min on 10 cores, ~13 min on a 4-core runner.
